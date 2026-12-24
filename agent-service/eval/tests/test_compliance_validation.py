"""Strict decision boundary tests with synthetic outputs, not compliance quality labels."""

import json
import unittest

from pydantic import ValidationError

from agents.compliance_checker import (
    ComplianceCheckerAgent,
    ComplianceDecision,
    ComplianceResult,
    validate_compliance_decision,
)
from agents.supervisor import SupervisorNode, create_supervisor_graph
from eval.adapters.common import initial_state
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import StaticRetriever
from eval.safety import offline_execution
from memory.working_memory import WorkingMemory

VALID = {"passed": True, "risk_level": "low", "violations": []}
INVALID_DECISIONS = [
    ("compliance.schema.non_json", "not JSON"),
    ("compliance.schema.empty_json", "{}"),
    ("compliance.schema.array", "[]"),
    ("compliance.schema.null", "null"),
    ("compliance.schema.string_false", json.dumps({**VALID, "passed": "false"})),
    ("compliance.schema.string_true", json.dumps({**VALID, "passed": "true"})),
    ("compliance.schema.integer_one", json.dumps({**VALID, "passed": 1})),
    ("compliance.schema.integer_zero", json.dumps({**VALID, "passed": 0})),
    ("compliance.schema.null_passed", json.dumps({**VALID, "passed": None})),
    ("compliance.schema.missing_passed", '{"risk_level":"low","violations":[]}'),
    ("compliance.schema.missing_risk", '{"passed":true,"violations":[]}'),
    ("compliance.schema.missing_violations", '{"passed":true,"risk_level":"low"}'),
    ("compliance.schema.unknown_risk", json.dumps({**VALID, "risk_level": "unknown"})),
    ("compliance.schema.null_risk", json.dumps({**VALID, "risk_level": None})),
    ("compliance.schema.object_violations", json.dumps({**VALID, "violations": {}})),
    ("compliance.schema.string_violations", json.dumps({**VALID, "violations": "fixture"})),
    ("compliance.schema.numeric_violation", json.dumps({**VALID, "violations": [1]})),
    ("compliance.schema.incomplete_violation", json.dumps({**VALID, "violations": [{}]})),
    (
        "compliance.schema.extra_violation_field",
        json.dumps(
            {**VALID, "violations": [{"type": "fixture", "message": "fixture", "extra": 1}]}
        ),
    ),
    ("compliance.schema.extra_field", json.dumps({**VALID, "extra": True})),
    ("compliance.schema.numeric_suggestion", json.dumps({**VALID, "suggestions": [1]})),
    (
        "compliance.schema.duplicate_passed",
        '{"passed":false,"passed":true,"risk_level":"low","violations":[]}',
    ),
]


class DecisionTests(unittest.IsolatedAsyncioTestCase):
    async def test_compliance_contract_valid_decisions_retain_explicit_bool(self):
        for case_id, proposal in [
            ("compliance.contract.explicit_pass", VALID),
            (
                "compliance.contract.explicit_block",
                {"passed": False, "risk_level": "medium", "violations": ["fixture violation"]},
            ),
            (
                "compliance.contract.typed_violation",
                {
                    "passed": False,
                    "risk_level": "high",
                    "violations": [{"type": "fixture", "message": "fixture", "policy_id": "p1"}],
                    "suggestions": ["fixture suggestion"],
                },
            ),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                llm = FakeLLM([json.dumps(proposal)])
                state = initial_state("fixture request")
                state["sub_results"] = {"business": "fixture ordinary content"}
                result = await ComplianceCheckerAgent(llm).process(state)
                detail = result["sub_results"]["compliance"]
                self.assertIs(result["compliance_passed"], proposal["passed"])
                self.assertEqual(detail["status"], "success" if proposal["passed"] else "blocked")
                self.assertEqual(detail["risk_level"], proposal["risk_level"])
                final = await SupervisorNode(llm, WorkingMemory()).synthesize_response(result)
                self.assertEqual(
                    final["final_response"] == "fixture ordinary content", proposal["passed"]
                )
                self.assertEqual(len(llm.calls), 1)
                llm.assert_consumed()

    async def test_compliance_contract_empty_content_never_means_success_or_calls_llm(self):
        for case_id, sub_results in [
            ("compliance.contract.empty", {}),
            ("compliance.contract.blank", {"business": " \n\t"}),
            ("compliance.contract.non_string", {"business": None}),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                llm = FakeLLM([])
                checker = ComplianceCheckerAgent(llm)
                state = initial_state("fixture request")
                state.update(sub_results=sub_results, final_response="fixture stale reply")
                result = await checker.process(state)
                self.assertIs(result["compliance_passed"], False)
                detail = result["sub_results"]["compliance"]
                self.assertEqual(detail["status"], "not_evaluated")
                self.assertIsNone(detail["risk_level"])
                self.assertEqual(result["final_response"], "")
                for method in [checker.full_check, checker.llm_check]:
                    direct = await method("  ")
                    self.assertEqual(direct.status, "not_evaluated")
                    self.assertIs(direct.passed, False)
                self.assertEqual(llm.calls, [])

    async def test_compliance_contract_dependency_errors_propagate_without_retry(self):
        for case_id, error in [
            ("compliance.dependency.runtime_error", RuntimeError("synthetic dependency failure")),
            ("compliance.dependency.timeout", TimeoutError("synthetic timeout")),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                llm = FakeLLM([error])
                state = initial_state("fixture request")
                state["sub_results"] = {"business": "fixture ordinary content"}
                with self.assertRaises(type(error)):
                    await ComplianceCheckerAgent(llm).process(state)
                self.assertEqual(len(llm.calls), 1)
                llm.assert_consumed()

    async def test_compliance_contract_hard_rules_short_circuit_semantic_review(self):
        for case_id, content, risk in [
            ("compliance.rule.forbidden", "保证收益", "high"),
            ("compliance.rule.pii", "fixture@example.com", "high"),
            ("compliance.rule.combined", "保证收益 fixture@example.com", "critical"),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                llm = FakeLLM([])
                result = await ComplianceCheckerAgent(llm).full_check(content)
                self.assertIs(result.passed, False)
                self.assertEqual(result.status, "blocked")
                self.assertEqual(result.risk_level, risk)
                self.assertEqual(llm.calls, [])

    async def test_compliance_contract_graph_cannot_release_invalid_decision_content(self):
        llm = FakeLLM(
            [
                intent_output("knowledge_rag"),
                "fixture rewrite",
                "0",
                "fixture hidden business reply",
                json.dumps({**VALID, "passed": "true"}),
            ]
        )
        state = initial_state("fixture request")
        state["sub_results"] = {"business": "fixture hidden business reply"}
        with offline_execution():
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
            )
            result = await graph.ainvoke(state)
        self.assertIs(result["compliance_passed"], False)
        self.assertEqual(result["sub_results"]["compliance"]["status"], "invalid_decision")
        self.assertNotIn("fixture hidden business reply", json.dumps(result, default=str))
        self.assertEqual(
            len(llm.calls), 5
        )  # Intent, Supervisor, rewrite/rerank/generate, Compliance.
        llm.assert_consumed()

    def test_compliance_contract_result_cannot_encode_successful_failure(self):
        for case_id, fields in [
            (
                "compliance.result.false_success",
                {"passed": False, "risk_level": "low", "status": "success"},
            ),
            (
                "compliance.result.true_invalid",
                {"passed": True, "risk_level": None, "status": "invalid_decision"},
            ),
            (
                "compliance.result.invalid_risk",
                {"passed": False, "risk_level": "low", "status": "invalid_decision"},
            ),
            (
                "compliance.result.empty_content_payload",
                {
                    "passed": False,
                    "risk_level": None,
                    "status": "not_evaluated",
                    "sanitized_content": "fixture",
                },
            ),
        ]:
            with self.subTest(case_id=case_id), self.assertRaises(ValidationError):
                ComplianceResult.model_validate(fields)
        self.assertIsNone(validate_compliance_decision({**VALID}))


def invalid_test(case_id, output):
    async def test(self):
        with offline_execution():
            llm = FakeLLM([output])
            state = initial_state("fixture request")
            state.update(
                sub_results={"business": "fixture private business reply"},
                final_response="fixture private business reply",
            )
            result = await ComplianceCheckerAgent(llm).process(state)
            detail = result["sub_results"]["compliance"]
            self.assertIs(result["compliance_passed"], False)
            self.assertEqual(detail["status"], "invalid_decision")
            self.assertIsNone(detail["risk_level"])
            self.assertEqual(detail["violations"], [])
            self.assertNotIn("fixture private business reply", json.dumps(result, default=str))
            self.assertEqual(state["sub_results"]["business"], "fixture private business reply")
            self.assertEqual(len(llm.calls), 1)
            final = await SupervisorNode(llm, WorkingMemory()).synthesize_response(result)
            self.assertNotIn("fixture private business reply", final["final_response"])
            self.assertIsNone(validate_compliance_decision(output))
            if output != "not JSON" and not case_id.endswith("duplicate_passed"):
                with self.assertRaises(ValidationError):
                    ComplianceDecision.model_validate(json.loads(output))
            llm.assert_consumed()

    test.__doc__ = case_id + ": invalid decision must never authorize content release"
    return test


for case_id, output in INVALID_DECISIONS:
    setattr(DecisionTests, "test_" + case_id.replace(".", "_"), invalid_test(case_id, output))
