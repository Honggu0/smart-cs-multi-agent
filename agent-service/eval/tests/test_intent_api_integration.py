"""Exercise actual API handlers and Graph without dotenv, Redis or model services."""

import importlib
import json
import unittest
from unittest.mock import AsyncMock, patch

from agents.supervisor import create_supervisor_graph
from api.auth import Principal
from eval.fixtures.auth import settings
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import StaticRetriever
from eval.safety import offline_execution


class IntentAPIIntegrationTests(unittest.IsolatedAsyncioTestCase):
    def api_module(self):
        self.auth = settings()
        self.enterContext(patch("api.auth.get_auth_settings", return_value=self.auth))
        with (
            patch("dotenv.load_dotenv", return_value=False),
            patch("memory.long_term.LongTermMemory", return_value=StaticRetriever()),
            patch("memory.short_term.ShortTermMemory", return_value=AsyncMock()),
            patch("mcp.mcp_server.create_default_tools"),
        ):
            return importlib.import_module("api.main")

    async def test_api_invalid_intent_returns_clarification_without_response_schema_error(self):
        with offline_execution():
            api = self.api_module()
            llm = FakeLLM(["not json"])
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
            )
            memory = AsyncMock()
            with patch.object(api, "graph", graph), patch.object(api, "short_term_memory", memory):
                result = await api.chat(
                    api.ChatRequest(
                        message="fixture", session_id=self.auth.create_session("fixture-user-a")
                    ),
                    principal=Principal(user_id="fixture-user-a"),
                )
            self.assertEqual(result.intent, "unknown")
            self.assertFalse(result.compliance_passed)
            self.assertEqual(
                [step.agent for step in result.trace_steps],
                ["hydrate_context", "intent_router", "intent_gate", "clarification"],
            )
            self.assertTrue(result.response)
            self.assertEqual(memory.add_message.await_count, 2)
            llm.assert_consumed()

    async def test_api_invalid_intent_stream_reports_actual_nodes_and_successful_delivery(self):
        with offline_execution():
            api = self.api_module()
            llm = FakeLLM(["not json"])
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
            )
            memory = AsyncMock()
            request = AsyncMock()
            request.is_disconnected.return_value = False
            with patch.object(api, "graph", graph), patch.object(api, "short_term_memory", memory):
                response = await api.chat_stream(
                    api.ChatRequest(
                        message="fixture", session_id=self.auth.create_session("fixture-user-a")
                    ),
                    request,
                    principal=Principal(user_id="fixture-user-a"),
                )
                chunks = [chunk async for chunk in response.body_iterator]
            events = []
            for chunk in chunks:
                event, data = chunk.strip().split("\n", 1)
                events.append(
                    (event.removeprefix("event: "), json.loads(data.removeprefix("data: ")))
                )
            traces = [data for event, data in events if event == "trace"]
            self.assertEqual(
                [(step["agent"], step["status"]) for step in traces],
                [
                    (agent, status)
                    for agent in [
                        "hydrate_context",
                        "intent_router",
                        "intent_gate",
                        "clarification",
                    ]
                    for status in ["running", "completed"]
                ],
            )
            result = next(data for event, data in events if event == "result")
            self.assertEqual(result["intent"], "unknown")
            self.assertFalse(result["compliance_passed"])
            self.assertEqual(events[-1], ("done", {"ok": True}))
            self.assertEqual(memory.add_message.await_count, 2)
            llm.assert_consumed()

    async def test_api_valid_route_preserves_legacy_response_field(self):
        with offline_execution():
            api = self.api_module()
            llm = FakeLLM(
                [
                    intent_output(),
                    '{"action":"query","ticket_id":"fixture-missing"}',
                    '{"passed":true,"risk_level":"low","violations":[]}',
                ]
            )
            graph = create_supervisor_graph(
                llm=llm, long_term_memory=StaticRetriever(), enable_checkpointing=False
            )
            with (
                patch.object(api, "graph", graph),
                patch.object(api, "short_term_memory", AsyncMock()),
            ):
                result = await api.chat(
                    api.ChatRequest(
                        message="fixture", session_id=self.auth.create_session("fixture-user-a")
                    ),
                    principal=Principal(user_id="fixture-user-a"),
                )
            self.assertEqual(result.intent, "ticket_handler")
            self.assertEqual(
                api.next_agent_after(
                    "intent_gate",
                    {
                        "intent_result": {
                            "status": "success",
                            "result": json.loads(intent_output()),
                            "validation_errors": [],
                        }
                    },
                ),
                "supervisor",
            )
            self.assertEqual(
                api.next_agent_after(
                    "supervisor_route",
                    {"route_target": "ticket_handler", "intent": "knowledge_rag"},
                ),
                "ticket_handler",
            )
            self.assertEqual(
                [step.agent for step in result.trace_steps],
                [
                    "hydrate_context",
                    "intent_router",
                    "intent_gate",
                    "supervisor",
                    "ticket_handler",
                    "compliance_check",
                    "synthesize",
                ],
            )
            llm.assert_consumed()
