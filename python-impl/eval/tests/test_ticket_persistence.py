"""Phase 18: durable Ticket behavior, isolated databases, no model/network calls."""

import importlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

from eval.fixtures.auth import settings
from eval.fixtures.memory_backends import StaticRetriever
from mcp.mcp_server import MCPToolServer
from mcp.sqlite_ticket_store import SQLiteTicketStore
from mcp.ticket_contracts import TicketAction
from mcp.ticket_tools import TicketToolClient, register_ticket_tools

ROOT = Path(__file__).resolve().parents[2]


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.path = Path(self.temporary.name) / "nested" / "tickets.sqlite3"
        self.store = SQLiteTicketStore(self.path)

    def create(self, summary="synthetic summary"):
        return self.store.create("complaint", "normal", summary, "private details", "owner-a")

    def test_reopen_preserves_fields_and_ownership(self):
        ticket = self.create()
        reopened = SQLiteTicketStore(self.path)
        self.assertEqual(reopened.query(ticket["ticket_id"], "owner-a").ticket, ticket)
        denied = reopened.query(ticket["ticket_id"], "owner-b")
        self.assertEqual(denied.status, "forbidden")
        self.assertIsNone(denied.ticket)
        self.assertEqual(reopened.query("unknown", "owner-a").status, "not_found")
        self.assertEqual(len(reopened.query_by_user("owner-a")), 1)
        self.assertEqual(reopened.query_by_user("owner-b"), [])

    def test_separate_process_restart(self):
        ticket = self.create()
        script = (
            "import json,sys; from mcp.sqlite_ticket_store import SQLiteTicketStore; "
            "print(json.dumps(SQLiteTicketStore(sys.argv[1]).query(sys.argv[2], "
            "'owner-a').model_dump()))"
        )
        completed = subprocess.run(
            [sys.executable, "-B", "-c", script, str(self.path), ticket["ticket_id"]],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=30,
        )
        self.assertEqual(json.loads(completed.stdout)["ticket"], ticket)

    def test_insert_collision_rolls_back_without_overwrite(self):
        with patch("mcp.sqlite_ticket_store.uuid.uuid4") as identifier:
            identifier.return_value.hex = "abcdef" * 6
            first = self.create("first")
            with self.assertRaises(sqlite3.IntegrityError):
                self.create("second")
        self.assertEqual(self.store.query(first["ticket_id"], "owner-a").ticket, first)
        self.assertEqual(len(self.store.query_by_user("owner-a")), 1)

    def test_transaction_exception_rolls_back(self):
        with self.assertRaises(RuntimeError), self.store._connection() as connection:
            connection.execute(
                "INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                ("rollback", "t", "p", "created", "s", "d", "owner-a", "now", "now"),
            )
            raise RuntimeError("synthetic transaction failure")
        self.assertEqual(self.store.query("rollback", "owner-a").status, "not_found")

    def test_sql_parameters_and_identity_checks(self):
        content = "'); DROP TABLE tickets; --"
        ticket = self.create(content)
        self.assertEqual(
            self.store.query(ticket["ticket_id"], "owner-a").ticket["summary"], content
        )
        self.assertEqual(self.store.query(content, "owner-a").status, "not_found")
        for identity in [None, "", " ", 3]:
            with self.subTest(identity=identity):
                result = self.store.query(ticket["ticket_id"], identity)
                self.assertEqual(result.status, "forbidden")
                self.assertIsNone(result.ticket)

    def test_corrupt_or_unsupported_database_not_reset(self):
        for name, content in [("corrupt", b"not sqlite"), ("future", None), ("wrong", None)]:
            path = self.path.parent / name
            if content:
                path.write_bytes(content)
            else:
                with closing(sqlite3.connect(path)) as connection, connection:
                    connection.execute("CREATE TABLE unrelated (payload TEXT)")
                    connection.execute("PRAGMA user_version=" + ("2" if name == "future" else "1"))
            before = path.read_bytes()
            with (
                self.subTest(database=name),
                self.assertRaises((ValueError, sqlite3.DatabaseError)),
            ):
                SQLiteTicketStore(path)
            self.assertEqual(path.read_bytes(), before)

    def test_invalid_database_path_fails(self):
        with self.assertRaises(sqlite3.OperationalError):
            SQLiteTicketStore(self.path.parent)


class ToolPersistenceTests(unittest.IsolatedAsyncioTestCase):
    async def test_tools_reopen_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "tickets.sqlite3"

            def client():
                server = MCPToolServer()
                register_ticket_tools(server, SQLiteTicketStore(path))
                return TicketToolClient(server)

            ticket = await client().create(
                TicketAction(action="create", summary="persisted", details="private"), "owner-a"
            )
            result = await client().query(ticket["ticket_id"], "owner-a")
            self.assertEqual(result.ticket, ticket)
            denied = await client().query(ticket["ticket_id"], "owner-b")
            self.assertEqual(denied.status, "forbidden")
            self.assertIsNone(denied.ticket)
            self.assertEqual(len(SQLiteTicketStore(path).query_by_user("owner-a")), 1)

    async def test_api_lifespan_injects_durable_repository(self):
        with (
            tempfile.TemporaryDirectory() as temporary,
            patch("dotenv.load_dotenv"),
            patch("memory.long_term.LongTermMemory", return_value=StaticRetriever()),
        ):
            api = importlib.import_module("api.main")
            path = Path(temporary) / "api.sqlite3"
            captured = []

            def graph(**kwargs):
                captured.append(kwargs["ticket_tool_client"])
                return object()

            with (
                patch.dict(os.environ, {"TICKET_DB_PATH": str(path)}),
                patch.object(api, "get_auth_settings", return_value=settings()),
                patch.object(api, "init_tracer"),
                patch.object(api, "long_term_memory"),
                patch.object(api, "mcp_server", MCPToolServer()),
                patch.object(api, "create_supervisor_graph", side_effect=graph),
                patch.object(api, "graph", None),
            ):
                async with api.lifespan(api.app):
                    ticket = await captured[-1].create(
                        TicketAction(action="create", summary="restart", details="private"),
                        "owner-a",
                    )
                async with api.lifespan(api.app):
                    result = await captured[-1].query(ticket["ticket_id"], "owner-a")
                    self.assertEqual(result.ticket, ticket)
                    self.assertEqual(
                        (await captured[-1].query(ticket["ticket_id"], "owner-b")).status,
                        "forbidden",
                    )
