"""Deterministic ownership tests; fixture IDs are synthetic, not model-quality data."""

import json
import unittest
from unittest.mock import patch

from pydantic import ValidationError

from agents.supervisor import create_supervisor_graph
from agents.ticket_handler import TicketHandlerAgent, TicketQueryResult, TicketStore
from eval.adapters.common import initial_state
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import StaticRetriever
from eval.safety import offline_execution


class OwnershipTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.store = TicketStore()
        self.seed = self.store.create(
            "general", "medium", "owner-only-summary", "owner-only-details", "owner-a"
        )

    def test_ticket_ownership_store_authorizes_before_returning_payload(self):
        for case_id, requester, status in [
            ("ticket.ownership.same_user_store", "owner-a", "success"),
            ("ticket.ownership.cross_user_store", "owner-b", "forbidden"),
            ("ticket.ownership.empty_identity", "", "forbidden"),
            ("ticket.ownership.blank_identity", "  ", "forbidden"),
            ("ticket.ownership.no_identity", None, "forbidden"),
            ("ticket.ownership.numeric_identity", 1, "forbidden"),
        ]:
            with self.subTest(case_id=case_id):
                lookup = self.store.query(self.seed["ticket_id"], requester)
                self.assertEqual(lookup.status, status)
                if status == "success":
                    self.assertEqual(lookup.ticket["summary"], self.seed["summary"])
                    self.assertEqual(lookup.ticket["details"], self.seed["details"])
                    # Query results cannot be used to mutate the owner in the real store.
                    lookup.ticket["user_id"] = "owner-b"
                    self.assertEqual(
                        self.store.query(self.seed["ticket_id"], "owner-b").status, "forbidden"
                    )
                else:
                    self.assertIsNone(lookup.ticket)
        with self.assertRaises(TypeError):
            self.store.query(self.seed["ticket_id"])

    def test_ticket_ownership_unknown_store_has_explicit_status_without_payload(self):
        lookup = self.store.query("fixture-missing", "owner-a")
        self.assertEqual(lookup.status, "not_found")
        self.assertIsNone(lookup.ticket)

    def test_ticket_ownership_denied_result_cannot_carry_data(self):
        for status in ["forbidden", "not_found"]:
            with self.subTest(status=status), self.assertRaises(ValidationError):
                TicketQueryResult(status=status, ticket=self.seed)
        with self.assertRaises(ValidationError):
            TicketQueryResult(status="success")

    async def test_ticket_ownership_agent_status_content_and_no_write(self):
        for case_id, requester, ticket_id, status, visible in [
            ("ticket.ownership.same_user", "owner-a", self.seed["ticket_id"], "success", True),
            ("ticket.ownership.cross_user", "owner-b", self.seed["ticket_id"], "forbidden", False),
            ("ticket.ownership.unknown", "owner-a", "fixture-missing", "not_found", False),
        ]:
            llm = FakeLLM([json.dumps({"action": "query", "ticket_id": ticket_id})])
            with (
                self.subTest(case_id=case_id),
                offline_execution(),
                patch.object(self.store, "create", wraps=self.store.create) as create,
                patch.object(self.store, "update_status", wraps=self.store.update_status) as update,
            ):
                result = await TicketHandlerAgent(llm, self.store).process(
                    initial_state("fixture query", requester)
                )
                self.assertEqual(result["ticket_action_result"]["status"], status)
                reply = result["sub_results"]["ticket_handler"]
                self.assertEqual("owner-only-summary" in reply, visible)
                if not visible:
                    serialized = json.dumps(result, default=str)
                    self.assertNotIn("owner-only-summary", serialized)
                    self.assertNotIn("owner-only-details", serialized)
                    if requester != "owner-a":
                        self.assertNotIn("owner-a", serialized)
                create.assert_not_called()
                update.assert_not_called()
                llm.assert_consumed()
            self.assertEqual(len(self.store.query_by_user("owner-a")), 1)

    async def test_ticket_ownership_no_llm_on_direct_authorization_and_no_unscoped_agent_query(
        self,
    ):
        llm = FakeLLM([])
        agent = TicketHandlerAgent(llm, self.store)
        result = await agent.query_ticket(self.seed["ticket_id"], "owner-b")
        self.assertEqual(result.status.value, "forbidden")
        self.assertEqual(llm.calls, [])
        with self.assertRaises(TypeError):
            await agent.query_ticket(self.seed["ticket_id"])

    async def test_ticket_ownership_graph_never_passes_denied_content_to_compliance_or_final_reply(
        self,
    ):
        llm = FakeLLM(
            [
                intent_output(),
                json.dumps({"action": "query", "ticket_id": self.seed["ticket_id"]}),
                '{"passed":true,"risk_level":"low"}',
            ]
        )
        with (
            offline_execution(),
            patch("agents.ticket_handler.TicketStore", return_value=self.store),
            patch.object(self.store, "create", wraps=self.store.create) as create,
            patch.object(self.store, "update_status", wraps=self.store.update_status) as update,
        ):
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
            )
            result = await graph.ainvoke(initial_state("fixture query", "owner-b"))
            # Preserve the old incomplete Compliance script and characterize its new rejection.
            self.assertFalse(result["compliance_passed"])
            self.assertEqual(result["sub_results"]["compliance"]["status"], "invalid_decision")
            for payload in [
                json.dumps(result, default=str),
                json.dumps(llm.calls, ensure_ascii=False),
            ]:
                self.assertNotIn("owner-only-summary", payload)
                self.assertNotIn("owner-only-details", payload)
                self.assertNotIn("owner-a", payload)
            create.assert_not_called()
            update.assert_not_called()
        llm.assert_consumed()
