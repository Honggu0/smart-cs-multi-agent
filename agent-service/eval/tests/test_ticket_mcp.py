"""Synthetic execution-boundary tests; no model or business-quality claims."""

import json
import unittest
from unittest.mock import AsyncMock, patch

from agents.supervisor import create_supervisor_graph
from agents.ticket_handler import TicketAction, TicketHandlerAgent, TicketStore
from eval.adapters.common import initial_state
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import StaticRetriever
from eval.safety import offline_execution
from eval.tests.test_ticket_validation import INVALID_PROPOSALS
from mcp.mcp_server import MCPToolServer, ToolContext, create_default_tools
from mcp.ticket_tools import TicketToolClient, create_ticket_client

PROPOSAL = {"action": "create", "summary": "synthetic summary", "details": "synthetic details"}


class TicketMCPTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.store = TicketStore()
        self.client = create_ticket_client(self.store)
        self.server = self.client.server

    async def test_ticket_mcp_invalid_proposals_never_dispatch(self):
        for case_id, proposal, status in INVALID_PROPOSALS:
            with self.subTest(case_id=case_id), offline_execution():
                with patch.object(
                    self.server, "handle_jsonrpc", wraps=self.server.handle_jsonrpc
                ) as rpc:
                    result = await TicketHandlerAgent(
                        FakeLLM([proposal]), tool_client=self.client
                    ).process(initial_state("synthetic request"))
                self.assertEqual(result["ticket_action_result"]["status"], status)
                rpc.assert_not_called()
        self.assertEqual(self.store._tickets, {})

    async def test_ticket_mcp_create_and_query_use_real_dispatcher_and_same_repository(self):
        with (
            offline_execution(),
            patch.object(self.server, "handle_jsonrpc", wraps=self.server.handle_jsonrpc) as rpc,
        ):
            result = await TicketHandlerAgent(
                FakeLLM([json.dumps(PROPOSAL)]), tool_client=self.client
            ).process(initial_state("synthetic create"))
            self.assertEqual(result["ticket_action_result"]["status"], "success")
            ticket = self.store.query_by_user("fixture-user-a")[0]
            lookup = await self.client.query(ticket["ticket_id"], "fixture-user-a")
            self.assertEqual(lookup.ticket["summary"], PROPOSAL["summary"])
            self.assertEqual(len(self.store._tickets), 1)
            self.assertEqual(rpc.await_count, 2)
            for call in rpc.await_args_list:
                self.assertNotIn("user_id", call.args[0]["params"]["arguments"])
                self.assertEqual(call.kwargs["context"].user_id, "fixture-user-a")
        self.assertEqual(
            [r["tool"] for r in self.server.get_call_log()], ["ticket_create", "ticket_query"]
        )

    async def test_ticket_mcp_cross_user_denies_without_payload_or_write(self):
        seed = self.store.create(
            "general", "medium", "owner-only-summary", "owner-only-details", "owner-a"
        )
        for case_id, owner, status in [
            ("ticket.mcp.same_owner", "owner-a", "success"),
            ("ticket.mcp.cross_owner", "owner-b", "forbidden"),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                lookup = await self.client.query(seed["ticket_id"], owner)
                self.assertEqual(lookup.status, status)
                if owner != "owner-a":
                    self.assertNotIn("owner-only", lookup.model_dump_json())
                    self.assertIsNone(lookup.ticket)
        self.assertEqual(len(self.store._tickets), 1)
        self.assertEqual((await self.client.query("missing-ticket", "owner-a")).status, "not_found")

    async def test_ticket_mcp_public_request_cannot_supply_trusted_context(self):
        for case_id, arguments in [
            ("ticket.mcp.no_identity", PROPOSAL),
            ("ticket.mcp.argument_identity", {**PROPOSAL, "user_id": "owner-a"}),
            ("ticket.mcp.argument_context", {**PROPOSAL, "_context": {"user_id": "owner-a"}}),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                reply = await self.server.handle_jsonrpc(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "tools/call",
                        "context": {"user_id": "owner-a"},
                        "params": {"name": "ticket_create", "arguments": arguments},
                    }
                )
                self.assertFalse(reply["result"]["success"])
                self.assertIsNone(reply["result"]["result"])
        self.assertEqual(self.store._tickets, {})

    async def test_ticket_mcp_server_revalidates_actions_and_rejects_forged_owner(self):
        for case_id, arguments in [
            ("ticket.mcp.missing_fields", {"action": "create"}),
            ("ticket.mcp.wrong_action", {**PROPOSAL, "action": "update"}),
            ("ticket.mcp.forged_owner", {**PROPOSAL, "user_id": "other-owner"}),
            ("ticket.mcp.numeric_summary", {**PROPOSAL, "summary": 1}),
            ("ticket.mcp.missing_action", {"summary": "s", "details": "d"}),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                result = await self.server.call_tool(
                    "ticket_create", arguments, context=ToolContext(user_id="owner-a")
                )
                self.assertFalse(result.success)
                self.assertIsNone(result.result)
        self.assertEqual(self.store._tickets, {})

    async def test_ticket_mcp_missing_identity_is_fail_closed(self):
        for user_id in ["", "  ", None, 1, "anonymous"]:
            with (
                self.subTest(case_id="ticket.mcp.invalid_identity", user_id=user_id),
                offline_execution(),
            ):
                result = await TicketHandlerAgent(
                    FakeLLM([json.dumps(PROPOSAL)]), tool_client=self.client
                ).process(initial_state("synthetic request", user_id))
                self.assertEqual(result["ticket_action_result"]["status"], "tool_error")
        self.assertEqual(self.server.get_call_log(), [])
        self.assertEqual(self.store._tickets, {})

    async def test_ticket_mcp_handler_failure_is_redacted_and_never_retried(self):
        with (
            offline_execution(),
            patch.object(
                self.store, "create", side_effect=RuntimeError("SECRET_SENTINEL")
            ) as create,
        ):
            result = await TicketHandlerAgent(
                FakeLLM([json.dumps(PROPOSAL)]), tool_client=self.client
            ).process(initial_state("synthetic"))
        self.assertEqual(result["ticket_action_result"]["status"], "tool_error")
        self.assertNotIn("SECRET_SENTINEL", json.dumps(result, default=str))
        self.assertNotIn("SECRET_SENTINEL", json.dumps(self.server.get_call_log()))
        self.assertEqual(create.call_count, 1)
        self.assertEqual(self.store._tickets, {})

    async def test_ticket_mcp_post_commit_failure_is_unknown_outcome_without_retry(self):
        original = self.store.create

        def committed_then_failed(*args, **kwargs):
            original(*args, **kwargs)
            raise RuntimeError("synthetic lost acknowledgement")

        with (
            offline_execution(),
            patch.object(self.store, "create", side_effect=committed_then_failed) as create,
        ):
            result = await TicketHandlerAgent(
                FakeLLM([json.dumps(PROPOSAL)]), tool_client=self.client
            ).process(initial_state("synthetic"))
        self.assertEqual(result["ticket_action_result"]["status"], "tool_error")
        self.assertIn("未知", result["sub_results"]["ticket_handler"])
        self.assertEqual(create.call_count, 1)
        self.assertEqual(len(self.store._tickets), 1)

    async def test_ticket_mcp_transport_or_invalid_response_cannot_report_success(self):
        for case_id, reply in [
            ("ticket.mcp.transport_failure", RuntimeError("SECRET_SENTINEL")),
            (
                "ticket.mcp.invalid_response",
                {"jsonrpc": "2.0", "id": "wrong", "result": {"success": True, "result": {}}},
            ),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                rpc = (
                    AsyncMock(side_effect=reply)
                    if isinstance(reply, Exception)
                    else AsyncMock(return_value=reply)
                )
                with patch.object(self.server, "handle_jsonrpc", rpc):
                    result = await TicketHandlerAgent(
                        FakeLLM([json.dumps(PROPOSAL)]), tool_client=self.client
                    ).process(initial_state("synthetic"))
                self.assertEqual(result["ticket_action_result"]["status"], "tool_error")
                self.assertEqual(rpc.await_count, 1)
                self.assertNotIn("SECRET_SENTINEL", json.dumps(result, default=str))
        self.assertEqual(self.store._tickets, {})

    async def test_ticket_mcp_untrusted_success_payload_cannot_leak_another_owner(self):
        seed = self.store.create(
            "general", "medium", "private summary", "private details", "owner-a"
        )
        with patch.object(
            self.client, "_call", AsyncMock(return_value={"status": "success", "ticket": seed})
        ):
            result = await TicketHandlerAgent(FakeLLM([]), tool_client=self.client).query_ticket(
                seed["ticket_id"], "owner-b"
            )
        self.assertEqual(result.status.value, "tool_error")
        self.assertNotIn("private", result.model_dump_json())

    async def test_ticket_mcp_llm_exception_does_not_dispatch(self):
        with (
            offline_execution(),
            patch.object(self.server, "handle_jsonrpc", wraps=self.server.handle_jsonrpc) as rpc,
        ):
            with self.assertRaises(RuntimeError):
                await TicketHandlerAgent(
                    FakeLLM([RuntimeError("synthetic dependency")]), tool_client=self.client
                ).process(initial_state("synthetic"))
            rpc.assert_not_called()
        self.assertEqual(self.store._tickets, {})

    async def test_ticket_mcp_graph_uses_injected_tool_client(self):
        llm = FakeLLM(
            [
                intent_output(),
                json.dumps(PROPOSAL),
                '{"passed":true,"risk_level":"low","violations":[]}',
            ]
        )
        with offline_execution():
            graph = create_supervisor_graph(
                llm=llm,
                long_term_memory=StaticRetriever(),
                enable_checkpointing=False,
                ticket_tool_client=self.client,
            )
            result = await graph.ainvoke(initial_state("synthetic request"))
        self.assertEqual(len(self.store._tickets), 1)
        self.assertEqual(len(self.server.get_call_log()), 1)
        self.assertIn("synthetic summary", result["final_response"])
        llm.assert_consumed()

    async def test_ticket_mcp_default_registry_exposes_real_protected_ticket_tools(self):
        server = create_default_tools(MCPToolServer())
        tools = {tool["name"]: tool for tool in server.list_tools()}
        self.assertFalse(tools["ticket_create"]["read_only"])
        self.assertTrue(tools["ticket_query"]["read_only"])
        self.assertTrue(tools["ticket_create"]["requires_auth"])
        self.assertEqual(
            tools["ticket_create"]["inputSchema"]["properties"]["action"]["const"], "create"
        )
        client = TicketToolClient(server)
        with offline_execution():
            ticket = await client.create(TicketAction(**PROPOSAL), "owner-a")
            self.assertEqual((await client.query(ticket["ticket_id"], "owner-a")).status, "success")
            self.assertEqual(
                (await client.query(ticket["ticket_id"], "owner-b")).status, "forbidden"
            )
            denied = await server.call_tool("ticket_create", PROPOSAL)
            self.assertFalse(denied.success)
