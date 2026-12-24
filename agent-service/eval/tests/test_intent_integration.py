"""Actual LangGraph execution contracts; synthetic model outputs do not measure accuracy."""

import json
import unittest
from unittest.mock import AsyncMock, patch

from langchain_core.messages import HumanMessage

from agents.compliance_checker import ComplianceCheckerAgent
from agents.knowledge_rag import KnowledgeRAGAgent
from agents.supervisor import (
    SupervisorNode,
    create_supervisor_graph,
    intent_gate,
    route_after_intent_gate,
    route_to_agent,
)
from agents.ticket_handler import TicketHandlerAgent, TicketStore
from eval.adapters.common import initial_state
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import StaticRetriever
from eval.metrics.behavior_diff import compare_behavior
from eval.run import ROOT, characterize, load_cases, load_change_contract
from eval.safety import offline_execution
from memory.working_memory import WorkingMemory

FIXTURE = ROOT / "eval/fixtures/intent_integration_cases.jsonl"
CASES = load_cases(FIXTURE)
CONTRACT, BASELINE = load_change_contract(
    ROOT
    / "eval/contracts/ticket-persistence-ticket-mcp-embedding-provider-integration-regression-v1.json",
    CASES,
    FIXTURE,
)


class IntegrationTests(unittest.IsolatedAsyncioTestCase):
    async def test_integration_invalid_schema_cases_never_call_supervisor_or_business(self):
        invalid_cases = [
            case
            for case in load_cases(ROOT / "eval/fixtures/intent_contract_cases.jsonl")
            if not case.inputs["valid_contract"] and not case.inputs["inject_llm_error"]
        ]
        for case in invalid_cases:
            with (
                self.subTest(case_id=case.case_id),
                offline_execution(),
                patch.object(
                    SupervisorNode,
                    "route_decision",
                    new=AsyncMock(side_effect=AssertionError("Supervisor must not execute")),
                ) as supervisor,
                patch.object(
                    TicketHandlerAgent,
                    "process",
                    new=AsyncMock(side_effect=AssertionError("Ticket must not execute")),
                ) as ticket,
                patch.object(
                    KnowledgeRAGAgent,
                    "process",
                    new=AsyncMock(side_effect=AssertionError("RAG must not execute")),
                ) as rag,
                patch.object(
                    ComplianceCheckerAgent,
                    "process",
                    new=AsyncMock(side_effect=AssertionError("Compliance must not execute")),
                ) as compliance,
            ):
                llm = FakeLLM([case.inputs["output"]])
                graph = create_supervisor_graph(
                    llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
                )
                state = initial_state("fixture current request")
                state.update(
                    intent="ticket_handler",
                    route_target="ticket_handler",
                    sub_results={"ticket_handler": "PRIVATE_STALE_REPLY"},
                    final_response="PRIVATE_STALE_REPLY",
                )
                result = await graph.ainvoke(state)
                self.assertEqual(result["intent_result"]["status"], "invalid_decision")
                self.assertIsNone(result["route_target"])
                self.assertIsNone(result["route_decision"])
                self.assertIsNone(result["intent"])
                self.assertTrue(result["clarification_used"])
                self.assertFalse(result["compliance_passed"])
                self.assertEqual(result["sub_results"], {})
                self.assertEqual(
                    [t["agent"] for t in result["trace_steps"]],
                    ["hydrate_context", "intent_router", "intent_gate", "clarification"],
                )
                self.assertNotIn("PRIVATE_STALE_REPLY", result["final_response"])
                self.assertNotIn("已转交", result["final_response"])
                self.assertNotIn("已生成", result["final_response"])
                for spy in [supervisor, ticket, rag, compliance]:
                    spy.assert_not_called()
                self.assertEqual(len(llm.calls), 1)
                llm.assert_consumed()

    async def test_integration_partial_second_turn_clears_checkpoint_route_and_business_results(
        self,
    ):
        llm = FakeLLM(
            [
                intent_output(),
                '{"action":"create","summary":"FIRST_TURN_CONTENT","details":"fixture details"}',
                '{"passed":true,"risk_level":"low","violations":[]}',
                "not json",
            ]
        )
        store = TicketStore()
        with (
            offline_execution(),
            patch("agents.ticket_handler.TicketStore", return_value=store),
            patch.object(store, "create", wraps=store.create) as create,
            patch.object(store, "update_status", wraps=store.update_status) as update,
        ):
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=True
            )
            config = {"configurable": {"thread_id": "fixture-stale-route"}}
            first = await graph.ainvoke(initial_state("fixture first query"), config)
            self.assertEqual(first["route_target"], "ticket_handler")
            self.assertEqual(create.call_count, 1)
            second = await graph.ainvoke(
                {"messages": [HumanMessage(content="fixture second query")]}, config
            )
            self.assertEqual(create.call_count, 1)
            update.assert_not_called()
            self.assertIsNone(second["route_target"])
            self.assertIsNone(second["route_decision"])
            self.assertIsNone(second["supervisor_route"])
            self.assertEqual(second["intent_result"]["status"], "invalid_decision")
            self.assertEqual(second["sub_results"], {})
            self.assertNotIn("FIRST_TURN_CONTENT", second["final_response"])
            self.assertEqual(len(second["messages"]), 4)
            self.assertEqual(
                [t["agent"] for t in second["trace_steps"]],
                ["hydrate_context", "intent_router", "intent_gate", "clarification"],
            )
        llm.assert_consumed()

    async def test_integration_supervisor_policy_uses_validated_route_without_llm_override(self):
        fields = json.loads(intent_output("knowledge_rag", 0.0))
        llm = FakeLLM(["ticket_handler"])
        state = initial_state("fixture conflicting raw message: create a ticket")
        state["intent_result"] = {"status": "success", "result": fields, "validation_errors": []}
        with offline_execution():
            result = await SupervisorNode(llm, WorkingMemory()).route_decision(state)
        self.assertEqual(result["intent_result"]["result"], fields)
        self.assertEqual(result["route_target"], "knowledge_rag")
        self.assertFalse(result["supervisor_fallback_used"])
        self.assertEqual(llm.calls, [])  # Conflicting old model output is never requested.
        self.assertEqual(result["messages"], state["messages"])

    async def test_integration_missing_or_malformed_state_cannot_bypass_gate(self):
        for case_id, fields in [
            ("integration.state.missing", None),
            ("integration.state.incomplete_success", {"status": "success", "result": {}}),
            (
                "integration.state.unknown_agent",
                {
                    "status": "success",
                    "result": {**json.loads(intent_output()), "suggested_agent": "planner"},
                },
            ),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                llm = FakeLLM([])
                state = initial_state("fixture")
                state.update(intent_result=fields, route_target="ticket_handler")
                gated = intent_gate(state)
                self.assertEqual(route_after_intent_gate(gated), "clarification")
                self.assertIsNone(gated["route_target"])
                with self.assertRaises(ValueError):
                    await SupervisorNode(llm, WorkingMemory()).route_decision(state)
                with self.assertRaises(ValueError):
                    route_to_agent(state)
                self.assertEqual(llm.calls, [])

    async def test_integration_intent_dependency_error_propagates_without_business_or_retry(self):
        llm = FakeLLM([RuntimeError("synthetic intent dependency failure")])
        store = TicketStore()
        with (
            offline_execution(),
            patch("agents.ticket_handler.TicketStore", return_value=store),
            patch.object(store, "create", wraps=store.create) as create,
        ):
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
            )
            with self.assertRaises(RuntimeError):
                await graph.ainvoke(initial_state("fixture"))
            create.assert_not_called()
        self.assertEqual(len(llm.calls), 1)
        llm.assert_consumed()


def case_test(case):
    async def test(self):
        result = await characterize(case)
        self.assertIsNone(result.harness_error, result.model_dump())
        diff = compare_behavior(result, BASELINE[case.case_id], CONTRACT.expectations[case.case_id])
        self.assertEqual(
            diff["kind"],
            "intentional_behavior_change"
            if CONTRACT.expectations[case.case_id].intentional
            else "unchanged",
            diff,
        )
        self.assertEqual(diff["after_contract_mismatches"], [])
        for turn in result.observation.observed["turns"]:
            if turn["intent_status"] == "invalid_decision":
                self.assertEqual(turn["side_effect_count"], 0)
                self.assertEqual(turn["llm_call_count"], 1)
            else:
                self.assertIn(
                    turn["route_target"], {"knowledge_rag", "ticket_handler", "compliance_checker"}
                )

    test.__doc__ = case.case_id + ": frozen old Graph versus integrated Graph execution"
    return test


for case in CASES:
    setattr(IntegrationTests, "test_" + case.case_id.replace(".", "_"), case_test(case))
