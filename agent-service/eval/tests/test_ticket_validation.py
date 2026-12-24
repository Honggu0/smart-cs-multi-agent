"""Synthetic engineering boundary tests; no business quality metric claims."""

import json
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from agents.supervisor import create_supervisor_graph
from agents.ticket_handler import TicketAction, TicketHandlerAgent, TicketStore
from eval.adapters.common import initial_state
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import StaticRetriever
from eval.safety import offline_execution

INVALID_PROPOSALS = [
    ("ticket.schema.non_json", "not json", "invalid_action"),
    ("ticket.schema.array", "[]", "invalid_action"),
    ("ticket.schema.null", "null", "invalid_action"),
    ("ticket.schema.missing_action", "{}", "invalid_action"),
    ("ticket.schema.numeric_action", '{"action":1}', "invalid_action"),
    ("ticket.schema.boolean_action", '{"action":true}', "invalid_action"),
    ("ticket.schema.unknown", '{"action":"delete"}', "unsupported_action"),
    ("ticket.schema.update", '{"action":"update"}', "unsupported_action"),
    ("ticket.schema.missing_query_id", '{"action":"query"}', "insufficient_context"),
    ("ticket.schema.null_query_id", '{"action":"query","ticket_id":null}', "insufficient_context"),
    ("ticket.schema.blank_query_id", '{"action":"query","ticket_id":"  "}', "insufficient_context"),
    ("ticket.schema.numeric_query_id", '{"action":"query","ticket_id":123}', "invalid_action"),
    (
        "ticket.schema.query_id_whitespace",
        '{"action":"query","ticket_id":"TK 1"}',
        "invalid_action",
    ),
    ("ticket.schema.empty_create", '{"action":"create"}', "invalid_action"),
    ("ticket.schema.missing_details", '{"action":"create","summary":"fixture"}', "invalid_action"),
    (
        "ticket.schema.blank_summary",
        '{"action":"create","summary":"  ","details":"fixture"}',
        "invalid_action",
    ),
    (
        "ticket.schema.numeric_details",
        '{"action":"create","summary":"fixture","details":1}',
        "invalid_action",
    ),
    (
        "ticket.schema.bad_priority",
        '{"action":"create","summary":"fixture","details":"fixture","priority":"INVALID"}',
        "invalid_action",
    ),
    (
        "ticket.schema.blank_type",
        '{"action":"create","summary":"fixture","details":"fixture","ticket_type":" "}',
        "invalid_action",
    ),
    (
        "ticket.schema.extra_field",
        '{"action":"create","summary":"fixture","details":"fixture","unexpected":true}',
        "invalid_action",
    ),
    (
        "ticket.schema.duplicate_action",
        '{"action":"query","action":"create","summary":"fixture","details":"fixture"}',
        "invalid_action",
    ),
]


class FailClosedTests(unittest.IsolatedAsyncioTestCase):
    async def test_ticket_schema_graph_clarifies_without_writing_or_changing_downstream_contract(
        self,
    ):
        store = TicketStore()
        llm = FakeLLM(
            [
                intent_output(),
                '{"action":"query"}',
                '{"passed":true,"risk_level":"low"}',
            ]
        )
        with (
            offline_execution(),
            patch("agents.ticket_handler.TicketStore", return_value=store),
            patch.object(store, "create", wraps=store.create) as create,
            patch.object(store, "update_status", wraps=store.update_status) as update,
        ):
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
            )
            result = await graph.ainvoke(initial_state("fixture query request"))
            create.assert_not_called()
            update.assert_not_called()
            # This unchanged script omits required violations; the new Compliance gate blocks it.
            self.assertFalse(result["compliance_passed"])
            self.assertEqual(result["sub_results"]["compliance"]["status"], "invalid_decision")
            self.assertNotIn("ticket_id", result["final_response"])
            self.assertIsInstance(result["sub_results"]["ticket_handler"], str)
            self.assertNotIn("ticket_action_result", result)
        llm.assert_consumed()

    async def test_ticket_schema_invalid_inputs_never_call_write_methods(self):
        for case_id, output, expected_status in INVALID_PROPOSALS:
            with self.subTest(case_id=case_id), offline_execution():
                store = TicketStore()
                llm = FakeLLM([output])
                with (
                    patch.object(store, "create", wraps=store.create) as create,
                    patch.object(store, "update_status", wraps=store.update_status) as update,
                ):
                    result = await TicketHandlerAgent(llm, store).process(initial_state("fixture"))
                    self.assertEqual(result["ticket_action_result"]["status"], expected_status)
                    create.assert_not_called()
                    update.assert_not_called()
                self.assertEqual(store.query_by_user("fixture-user-a"), [])
                self.assertEqual(len(llm.calls), 1)
                if expected_status == "insufficient_context":
                    self.assertEqual(
                        result["ticket_action_result"]["missing_fields"], ["ticket_id"]
                    )
                    self.assertIn("ticket_id", result["sub_results"]["ticket_handler"])
                llm.assert_consumed()

    async def test_ticket_schema_minimal_create_defaults_and_explicit_fields_preserved(self):
        for case_id, optional in [
            ("ticket.schema.minimal_create", {}),
            ("ticket.schema.explicit_create", {"ticket_type": "refund", "priority": "urgent"}),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                proposal = {
                    "action": "create",
                    "summary": " fixture summary ",
                    "details": "fixture details",
                    **optional,
                }
                store = TicketStore()
                llm = FakeLLM([json.dumps(proposal)])
                result = await TicketHandlerAgent(llm, store).process(initial_state("fixture"))
                self.assertEqual(result["ticket_action_result"]["status"], "success")
                tickets = store.query_by_user("fixture-user-a")
                self.assertEqual(len(tickets), 1)
                self.assertEqual(tickets[0]["summary"], proposal["summary"])
                self.assertEqual(tickets[0]["details"], proposal["details"])
                self.assertEqual(tickets[0]["type"], optional.get("ticket_type", "general"))
                self.assertEqual(tickets[0]["priority"], optional.get("priority", "medium"))
                llm.assert_consumed()

    async def test_ticket_schema_dependency_exception_propagates_without_write_or_retry(self):
        with offline_execution():
            store = TicketStore()
            llm = FakeLLM([RuntimeError("synthetic dependency failure")])
            with patch.object(store, "create", wraps=store.create) as create:
                with self.assertRaisesRegex(RuntimeError, "synthetic dependency failure"):
                    await TicketHandlerAgent(llm, store).process(initial_state("fixture"))
                create.assert_not_called()
            self.assertEqual(len(llm.calls), 1)
            llm.assert_consumed()

    async def test_ticket_schema_create_boundary_revalidates_instances_and_action(self):
        store = TicketStore()
        agent = TicketHandlerAgent(FakeLLM([]), store)
        proposals = [
            TicketAction(action="query", ticket_id="fixture-id"),
            TicketAction(action="update"),
            TicketAction.model_construct(action="create", summary=None, details="fixture"),
            TicketAction(action="create", summary="fixture", details="fixture").model_copy(
                update={"priority": "INVALID"}
            ),
        ]
        with patch.object(store, "create", wraps=store.create) as create:
            for proposal in proposals:
                with (
                    self.subTest(action=proposal.action),
                    self.assertRaises((ValueError, ValidationError)),
                ):
                    await agent.create_ticket(proposal, "fixture-user-a")
            create.assert_not_called()
