"""Current in-memory ticket repository. Persistence remains a separate phase."""

import uuid
from datetime import datetime
from typing import Protocol

from mcp.ticket_contracts import TicketQueryResult, TicketStatus


class TicketRepository(Protocol):
    def create(
        self, ticket_type: str, priority: str, summary: str, details: str, user_id: str
    ) -> dict: ...

    def query(self, ticket_id: str, requesting_user_id: str) -> TicketQueryResult: ...


class TicketStore:
    """内存工单存储（生产环境应替换为数据库）"""

    def __init__(self):
        self._tickets: dict[str, dict] = {}

    def create(
        self, ticket_type: str, priority: str, summary: str, details: str, user_id: str
    ) -> dict:
        ticket_id = f"TK-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
        ticket = {
            "ticket_id": ticket_id,
            "type": ticket_type,
            "priority": priority,
            "status": TicketStatus.CREATED.value,
            "summary": summary,
            "details": details,
            "user_id": user_id,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
        }
        self._tickets[ticket_id] = ticket
        return ticket

    def query(self, ticket_id: str, requesting_user_id: str) -> TicketQueryResult:
        """Enforce ownership before returning data; identity must come from trusted context."""
        ticket = self._tickets.get(ticket_id)
        if ticket is None:
            return TicketQueryResult(status="not_found")
        if (
            not isinstance(requesting_user_id, str)
            or not requesting_user_id.strip()
            or ticket.get("user_id") != requesting_user_id
        ):
            return TicketQueryResult(status="forbidden")
        return TicketQueryResult(status="success", ticket=dict(ticket))

    def query_by_user(self, user_id: str) -> list[dict]:
        return [t for t in self._tickets.values() if t["user_id"] == user_id]

    def update_status(self, ticket_id: str, status: str) -> dict | None:
        ticket = self._tickets.get(ticket_id)
        if ticket:
            ticket["status"] = status
            ticket["updated_at"] = datetime.now().isoformat()
        return ticket
