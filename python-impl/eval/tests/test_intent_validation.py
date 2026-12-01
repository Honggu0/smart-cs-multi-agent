"""Standalone schema behavior, not Intent Accuracy, Entity F1 or calibration."""

import json
import unittest

from pydantic import ValidationError

from agents.intent_router import (
    IntentDecision,
    IntentResult,
    IntentRouterAgent,
    validate_intent_decision,
)
from agents.supervisor import create_supervisor_graph
from eval.adapters.common import initial_state
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.memory_backends import StaticRetriever
from eval.metrics.behavior_diff import compare_behavior
from eval.run import ROOT, characterize, load_cases, load_change_contract
from eval.safety import offline_execution

FIXTURE = ROOT / "eval/fixtures/intent_contract_cases.jsonl"
CASES = load_cases(FIXTURE)
CONTRACT, BASELINE = load_change_contract(
    ROOT
    / "eval/contracts/ticket-persistence-ticket-mcp-embedding-provider-component-regression-v1.json",
    CASES,
    FIXTURE,
)


class IntentTests(unittest.IsolatedAsyncioTestCase):
    def test_intent_contract_frozen_nan_case_compares_content_but_rejects_field_drift(self):
        # Legacy NaN is non-reflexive; comparison must preserve serialized types and fields.
        nan_case = next(case for case in CASES if case.case_id == "intent.confidence_nan")
        load_change_contract(
            ROOT
            / "eval/contracts/ticket-persistence-ticket-mcp-embedding-provider-component-regression-v1.json",
            [nan_case],
            FIXTURE,
        )
        altered = nan_case.model_copy(
            update={
                "expected_current_behavior": {
                    **nan_case.expected_current_behavior,
                    "confidence": "NaN",
                }
            }
        )
        with self.assertRaisesRegex(ValueError, "Original case changed"):
            load_change_contract(
                ROOT
                / "eval/contracts/ticket-persistence-ticket-mcp-embedding-provider-component-regression-v1.json",
                [altered],
                FIXTURE,
            )

    async def test_intent_contract_dependency_error_propagates_without_retry(self):
        llm = FakeLLM([RuntimeError("synthetic dependency error")])
        with offline_execution(), self.assertRaises(RuntimeError):
            await IntentRouterAgent(llm).classify("fixture request")
        self.assertEqual(len(llm.calls), 1)
        llm.assert_consumed()

    async def test_intent_contract_invalid_output_clears_stale_route_without_echoing_input(self):
        output = json.dumps({"suggested_agent": "PRIVATE_INVALID_VALUE"})
        llm = FakeLLM([output])
        state = initial_state("fixture request")
        state["intent"] = "knowledge_rag"
        with offline_execution():
            result = await IntentRouterAgent(llm).process(state)
        self.assertIsNone(result["intent"])
        detail = result["sub_results"]["intent_router"]
        self.assertEqual(detail["status"], "invalid_decision")
        self.assertIsNone(detail["suggested_agent"])
        self.assertNotIn("PRIVATE_INVALID_VALUE", json.dumps(detail))
        self.assertEqual(state["intent"], "knowledge_rag")
        llm.assert_consumed()

    def test_intent_contract_model_rejects_incoherent_result_and_complex_entities(self):
        valid = json.loads(
            next(
                case.inputs["output"]
                for case in CASES
                if case.case_id == "intent.valid_consultation"
            )
        )
        result = IntentResult.model_validate(valid)
        for fields in [
            {"status": "success"},
            {"status": "invalid_decision", "result": result},
        ]:
            with (
                self.subTest(case_id="intent.result.coherence", status=fields["status"]),
                self.assertRaises(ValidationError),
            ):
                IntentDecision.model_validate(fields)
        for entities in [{"nested": [1]}, {"null": None}, {"nan": float("nan")}]:
            with (
                self.subTest(
                    case_id="intent.entities.scalar_only",
                    entities_type=str(type(next(iter(entities.values())))),
                ),
                self.assertRaises(ValidationError),
            ):
                IntentResult.model_validate({**valid, "entities": entities})
        self.assertEqual(validate_intent_decision(valid).status, "invalid_decision")

    async def test_intent_contract_router_is_now_registered_in_real_graph(self):
        llm = FakeLLM(
            [
                '{"primary_intent":"transaction","secondary_intent":"fixture","confidence":0.9,"entities":{},"suggested_agent":"ticket_handler"}',
                '{"action":"query"}',
                '{"passed":true,"risk_level":"low","violations":[]}',
            ]
        )
        with offline_execution():
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
            )
            self.assertIn("intent_router", graph.get_graph().nodes)
            result = await graph.ainvoke(initial_state("fixture request"))
            self.assertIn("ticket_id", result["final_response"])
            self.assertEqual(result["intent_result"]["status"], "success")
            self.assertEqual(len(llm.calls), 3)
        llm.assert_consumed()


def case_test(case):
    async def test(self):
        result = await characterize(case)
        self.assertIsNone(result.harness_error)
        comparison = compare_behavior(
            result, BASELINE[case.case_id], CONTRACT.expectations[case.case_id]
        )
        self.assertEqual(comparison["after_contract_mismatches"], [])
        self.assertEqual(
            comparison["kind"],
            "intentional_behavior_change"
            if CONTRACT.expectations[case.case_id].intentional
            else "unchanged",
        )
        self.assertEqual(result.observation.observed["llm_call_count"], 1)
        if not case.inputs["inject_llm_error"]:
            decision = validate_intent_decision(case.inputs["output"])
            if case.inputs["valid_contract"]:
                self.assertEqual(decision.status, "success")
                fields = json.loads(case.inputs["output"])
                self.assertEqual(decision.result.model_dump(mode="json"), {**fields})
            else:
                self.assertEqual(decision.status, "invalid_decision")
                self.assertIsNone(decision.result)
                self.assertIsNone(decision.suggested_agent)
                self.assertIsNone(result.observation.observed["suggested_agent"])
                self.assertTrue(decision.validation_errors)

    test.__doc__ = case.case_id + ": measured component before versus strict decision after"
    return test


for case in CASES:
    setattr(IntentTests, "test_" + case.case_id.replace(".", "_"), case_test(case))
