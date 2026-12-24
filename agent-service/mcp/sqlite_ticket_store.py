"""Durable local Ticket repository; each operation owns its connection/transaction."""

import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from mcp.ticket_contracts import TicketQueryResult, TicketStatus

FIELDS = (
    "ticket_id",
    "type",
    "priority",
    "status",
    "summary",
    "details",
    "user_id",
    "created_at",
    "updated_at",
)


class SQLiteTicketStore:
    """SQLite persistence with owner enforcement before returning Ticket content.

    No automatic write retry, database reset, or in-memory fallback on failure.
    """

    def __init__(self, path: str | Path):
        self.path = Path(path).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as connection:
            version = connection.execute("PRAGMA user_version").fetchone()[0]
            tables = connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
            if version == 0 and not tables:
                columns = ", ".join(
                    f"{field} TEXT NOT NULL" + (" PRIMARY KEY" if field == "ticket_id" else "")
                    for field in FIELDS
                )
                connection.execute(f"CREATE TABLE tickets ({columns})")
                connection.execute("PRAGMA user_version=1")
            elif version != 1:
                raise ValueError("Unsupported Ticket database schema")
            schema = connection.execute("PRAGMA table_info(tickets)").fetchall()
            if (
                tuple(row[1] for row in schema) != FIELDS
                or any(row[2] != "TEXT" or row[3] != 1 for row in schema)
                or tuple(row[5] for row in schema) != (1, 0, 0, 0, 0, 0, 0, 0, 0)
            ):
                raise ValueError("Invalid Ticket database schema")

    @contextmanager
    def _connection(self):
        connection = sqlite3.connect(self.path, timeout=5)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def create(self, ticket_type, priority, summary, details, user_id) -> dict:
        ticket_id = f"TK-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        values = (
            ticket_id,
            ticket_type,
            priority,
            TicketStatus.CREATED.value,
            summary,
            details,
            user_id,
            datetime.now().isoformat(),
            datetime.now().isoformat(),
        )
        with self._connection() as connection:
            connection.execute("INSERT INTO tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", values)
        return dict(zip(FIELDS, values, strict=True))

    def query(self, ticket_id: str, requesting_user_id: str) -> TicketQueryResult:
        with self._connection() as connection:
            ticket = connection.execute(
                "SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)
            ).fetchone()
        if ticket is None:
            return TicketQueryResult(status="not_found")
        if (
            not isinstance(requesting_user_id, str)
            or not requesting_user_id.strip()
            or ticket["user_id"] != requesting_user_id
        ):
            return TicketQueryResult(status="forbidden")
        return TicketQueryResult(status="success", ticket=dict(ticket))

    def query_by_user(self, user_id: str) -> list[dict]:
        with self._connection() as connection:
            return [
                dict(row)
                for row in connection.execute(
                    "SELECT * FROM tickets WHERE user_id = ? ORDER BY rowid", (user_id,)
                )
            ]
