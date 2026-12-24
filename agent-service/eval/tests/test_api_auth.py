"""Local-demo auth and session boundary tests; all credentials are synthetic."""

import hashlib
import importlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

import httpx
from fastapi import HTTPException
from pydantic import ValidationError

from agents.supervisor import create_supervisor_graph
from eval.fixtures.auth import settings
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import StaticRetriever
from eval.safety import offline_execution
from mcp.ticket_tools import create_ticket_client
from memory.short_term import ShortTermMemory
from scripts.setup_local_auth import provision


class AuthContractTests(unittest.TestCase):
    def test_auth_tokens_are_bound_to_unique_principals(self):
        config = settings()
        self.assertEqual(config.authenticate("synthetic-a-token").user_id, "synthetic-a")
        self.assertEqual(config.authenticate("synthetic-b-token").user_id, "synthetic-b")
        for token in ["", "not-valid", "synthetic-a-token ", "a" * 513]:
            with (
                self.subTest(case_id="auth.invalid_token", token_length=len(token)),
                self.assertRaises(HTTPException) as failure,
            ):
                config.authenticate(token)
            self.assertEqual(failure.exception.status_code, 401)

    def test_auth_config_invalid_or_ambiguous_credentials_rejected(self):
        from api.auth import AuthSettings

        digest = hashlib.sha256(b"synthetic").hexdigest()
        for users in [
            {},
            {"a": digest, "b": digest},
            {"anonymous": digest},
            {"bad owner": digest},
            {"a": "not-a-hash"},
        ]:
            with (
                self.subTest(case_id="auth.invalid_configuration"),
                self.assertRaises(ValidationError),
            ):
                AuthSettings(users=users, session_signing_key="ab" * 32)

    def test_auth_session_binding_tamper_and_rotation(self):
        from api.auth import AuthSettings

        config = settings()
        session = config.create_session("synthetic-a")
        self.assertEqual(config.validate_session(session, "synthetic-a"), session)
        # SecretStr deliberately masks serialization; reconstruct as a config reload,
        # not from a redacted diagnostic dump.
        rebuilt = AuthSettings(
            users=dict(config.users),
            session_signing_key=config.session_signing_key.get_secret_value(),
        )
        self.assertEqual(rebuilt.validate_session(session, "synthetic-a"), session)
        for case_id, bad_session, user in [
            ("auth.session.wrong_owner", session, "synthetic-b"),
            (
                "auth.session.tampered",
                session[:-1] + ("0" if session[-1] != "0" else "1"),
                "synthetic-a",
            ),
            ("auth.session.legacy", "old-session", "synthetic-a"),
            ("auth.session.empty", "", "synthetic-a"),
        ]:
            with self.subTest(case_id=case_id), self.assertRaises(HTTPException) as failure:
                config.validate_session(bad_session, user)
            self.assertEqual(failure.exception.status_code, 403)
        rotated = AuthSettings(users=config.users, session_signing_key="cd" * 32)
        with self.assertRaises(HTTPException):
            rotated.validate_session(session, "synthetic-a")

    def test_auth_missing_or_malformed_config_fails_closed_without_error_payload(self):
        from api.auth import get_auth_settings

        with tempfile.TemporaryDirectory() as temporary:
            config_file = Path(temporary) / "auth.json"
            for content in [None, '{"private":"SYNTHETIC_SECRET_SENTINEL"}']:
                if content is not None:
                    config_file.write_text(content, encoding="utf-8")
                get_auth_settings.cache_clear()
                with (
                    patch.dict("os.environ", {"SMARTCS_AUTH_FILE": str(config_file)}),
                    self.assertRaises(HTTPException) as failure,
                ):
                    get_auth_settings()
                self.assertEqual(failure.exception.status_code, 503)
                self.assertNotIn("SYNTHETIC_SECRET_SENTINEL", failure.exception.detail)
                self.assertTrue(failure.exception.__suppress_context__)
            get_auth_settings.cache_clear()

    def test_auth_provisioning_is_exclusive_and_stores_only_token_digests_in_server_config(self):
        from api.auth import AuthSettings

        with tempfile.TemporaryDirectory() as temporary:
            folder = Path(temporary) / "local"
            provision(folder)
            content = (folder / "auth.json").read_text("utf-8")
            config = AuthSettings.model_validate_json(content)
            tokens = json.loads((folder / "demo-credentials.json").read_text("utf-8"))
            for user_id, token in tokens.items():
                self.assertGreaterEqual(len(token), 40)
                self.assertNotIn(token, content)
                self.assertEqual(config.authenticate(token).user_id, user_id)
            with self.assertRaises(FileExistsError):
                provision(folder)
            self.assertEqual((folder / "auth.json").read_text("utf-8"), content)


class APIAuthTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        with (
            patch("dotenv.load_dotenv", return_value=False),
            patch("memory.long_term.LongTermMemory", return_value=StaticRetriever()),
            patch("memory.short_term.ShortTermMemory", return_value=AsyncMock()),
        ):
            self.api = importlib.import_module("api.main")
        self.config = settings()
        self.enterContext(patch("api.auth.get_auth_settings", return_value=self.config))
        self.memory = ShortTermMemory()
        self.enterContext(patch.object(self.memory, "_get_redis", AsyncMock(return_value=None)))
        self.read = self.enterContext(
            patch.object(self.memory, "get_history", wraps=self.memory.get_history)
        )
        self.write = self.enterContext(
            patch.object(self.memory, "add_message", wraps=self.memory.add_message)
        )
        self.graph = AsyncMock()
        self.graph.ainvoke.return_value = {
            "final_response": "synthetic reply",
            "intent": "unknown",
            "compliance_passed": False,
            "trace_steps": [],
        }
        self.enterContext(patch.object(self.api, "graph", self.graph))
        self.enterContext(patch.object(self.api, "short_term_memory", self.memory))
        self.enterContext(offline_execution())
        self.client = await self.enterAsyncContext(
            httpx.AsyncClient(
                transport=httpx.ASGITransport(app=self.api.app), base_url="http://test"
            )
        )

    def headers(self, user="synthetic-a"):
        return {"Authorization": f"Bearer {user}-token"}

    def assert_no_business_access(self):
        self.read.assert_not_called()
        self.write.assert_not_called()
        self.graph.ainvoke.assert_not_called()
        self.graph.astream.assert_not_called()

    async def test_auth_all_sensitive_http_routes_require_token(self):
        for method, url, body in [
            ("POST", "/api/chat", {"message": "synthetic"}),
            ("POST", "/api/chat/stream", {"message": "synthetic"}),
            ("GET", "/api/history/legacy", None),
            ("GET", "/api/tools", None),
            ("POST", "/api/tools/call", {"name": "ticket_create"}),
            ("GET", "/api/metrics", None),
            ("GET", "/api/me", None),
        ]:
            with self.subTest(case_id=f"auth.no_token.{url}"):
                response = await self.client.request(method, url, json=body)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response.headers["www-authenticate"], "Bearer")
        self.assert_no_business_access()

    async def test_auth_unknown_or_wrong_scheme_cannot_access(self):
        for authorization in ["Bearer wrong-token", "Basic synthetic-a-token", "Bearer", ""]:
            response = await self.client.get("/api/me", headers={"Authorization": authorization})
            self.assertEqual(response.status_code, 401)
        self.assert_no_business_access()

    async def test_auth_me_reports_server_identity_not_body_identity(self):
        response = await self.client.get("/api/me", headers=self.headers("synthetic-b"))
        self.assertEqual(response.json(), {"user_id": "synthetic-b"})
        self.assertNotIn("token", response.text)

    async def test_auth_spoofed_body_user_denied_before_rest_or_sse(self):
        for endpoint in ["/api/chat", "/api/chat/stream"]:
            response = await self.client.post(
                endpoint,
                json={"message": "synthetic", "user_id": "synthetic-b"},
                headers=self.headers(),
            )
            self.assertEqual(response.status_code, 403)
            self.assertNotIn("text/event-stream", response.headers.get("content-type", ""))
        self.assert_no_business_access()

    async def test_auth_cross_owner_or_unsigned_session_denied_before_read_write_or_graph(self):
        session = self.config.create_session("synthetic-a")
        for case_id, requested, headers in [
            ("auth.cross_session", session, self.headers("synthetic-b")),
            ("auth.unsigned_session", "legacy-session", self.headers()),
        ]:
            with self.subTest(case_id=case_id):
                for endpoint in ["/api/chat", "/api/chat/stream"]:
                    response = await self.client.post(
                        endpoint,
                        json={"message": "synthetic", "session_id": requested},
                        headers=headers,
                    )
                    self.assertEqual(response.status_code, 403)
                response = await self.client.get(f"/api/history/{requested}", headers=headers)
                self.assertEqual(response.status_code, 403)
        self.assert_no_business_access()

    async def test_auth_valid_rest_uses_principal_and_same_owner_can_resume(self):
        first = await self.client.post(
            "/api/chat", json={"message": "synthetic"}, headers=self.headers()
        )
        self.assertEqual(first.status_code, 200)
        session = first.json()["session_id"]
        state = self.graph.ainvoke.call_args.args[0]
        self.assertEqual(state["user_id"], "synthetic-a")
        self.assertEqual(state["session_id"], session)
        self.assertEqual(
            self.graph.ainvoke.call_args.kwargs["config"]["configurable"]["thread_id"], session
        )
        second = await self.client.post(
            "/api/chat",
            json={"message": "follow-up", "session_id": session, "user_id": "synthetic-a"},
            headers=self.headers(),
        )
        self.assertEqual(second.status_code, 200)
        history = await self.client.get(f"/api/history/{session}", headers=self.headers())
        self.assertEqual(len(history.json()["messages"]), 4)
        other_session = self.config.create_session("synthetic-a")
        empty = await self.client.get(f"/api/history/{other_session}", headers=self.headers())
        self.assertEqual(empty.json()["messages"], [])

    async def test_auth_valid_sse_runs_real_graph_and_saves_owner_history(self):
        llm = FakeLLM(["not valid intent"])
        graph = create_supervisor_graph(
            llm=llm,
            short_term_memory=self.memory,
            long_term_memory=StaticRetriever(),
            enable_checkpointing=True,
        )
        with patch.object(self.api, "graph", graph):
            response = await self.client.post(
                "/api/chat/stream",
                json={"message": "synthetic current request"},
                headers=self.headers(),
            )
        self.assertEqual(response.status_code, 200)
        self.assertIn('event: done\ndata: {"ok": true}', response.text)
        first_event = response.text.split("\n\n")[0]
        session = json.loads(first_event.split("data: ", 1)[1])["session_id"]
        history = await self.client.get(f"/api/history/{session}", headers=self.headers())
        self.assertEqual(len(history.json()["messages"]), 2)
        self.assertEqual(self.config.validate_session(session, "synthetic-a"), session)
        llm.assert_consumed()

    async def test_auth_ticket_owner_comes_from_token_in_real_graph(self):
        from agents.ticket_handler import TicketStore

        store = TicketStore()
        tools = create_ticket_client(store)
        create = json.dumps(
            {
                "action": "create",
                "summary": "owner-private-summary",
                "details": "owner-private-details",
            }
        )
        safe = '{"passed":true,"risk_level":"low","violations":[]}'
        llm = FakeLLM([intent_output(), create, safe])
        graph = create_supervisor_graph(
            llm=llm,
            short_term_memory=self.memory,
            long_term_memory=StaticRetriever(),
            ticket_tool_client=tools,
            enable_checkpointing=False,
        )
        with patch.object(self.api, "graph", graph):
            result = await self.client.post(
                "/api/chat", json={"message": "synthetic create"}, headers=self.headers()
            )
        self.assertEqual(result.status_code, 200)
        ticket = store.query_by_user("synthetic-a")[0]
        self.assertEqual(len(store._tickets), 1)
        query = json.dumps({"action": "query", "ticket_id": ticket["ticket_id"]})
        query_llm = FakeLLM([intent_output(), query, safe])
        graph_b = create_supervisor_graph(
            llm=query_llm,
            short_term_memory=self.memory,
            long_term_memory=StaticRetriever(),
            ticket_tool_client=tools,
            enable_checkpointing=False,
        )
        with patch.object(self.api, "graph", graph_b):
            denied = await self.client.post(
                "/api/chat",
                json={"message": "synthetic query"},
                headers=self.headers("synthetic-b"),
            )
        self.assertEqual(denied.status_code, 200)
        self.assertNotIn("owner-private", denied.text)
        self.assertNotIn("owner-private", json.dumps(query_llm.calls))
        self.assertEqual(len(store._tickets), 1)
        llm.assert_consumed()
        query_llm.assert_consumed()

    async def test_auth_authenticated_raw_tool_endpoint_still_cannot_bypass_ticket_boundary(self):
        from mcp.mcp_server import MCPToolServer, create_default_tools

        server = create_default_tools(MCPToolServer())
        with patch.object(self.api, "mcp_server", server):
            response = await self.client.post(
                "/api/tools/call",
                headers=self.headers(),
                json={
                    "name": "ticket_create",
                    "arguments": {"action": "create", "summary": "s", "details": "d"},
                    "context": {"user_id": "synthetic-a"},
                },
            )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["success"])
        self.assertIsNone(response.json()["result"])

    async def test_auth_health_and_static_page_remain_public(self):
        self.assertEqual((await self.client.get("/health")).status_code, 200)
        page = await self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn('id="accessToken"', page.text)
