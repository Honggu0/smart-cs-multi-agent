"""Ticket tools over the existing in-process JSON-RPC dispatcher.

Identity travels out of band, never in model-proposed tool arguments. This local
adapter is not a remote MCP transport or a login/authentication implementation.
"""

from __future__ import annotations

import uuid
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, StrictStr, ValidationError

from mcp.mcp_server import MCPToolServer, ToolContext, ToolDefinition
from mcp.ticket_contracts import TicketAction, TicketQueryResult
from mcp.ticket_store import TicketRepository, TicketStore


class QueryArguments(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    ticket_id: StrictStr


class CreateArguments(TicketAction):
    action: Literal["create"]
    summary: str
    details: str


def register_ticket_tools(server: MCPToolServer, store: TicketRepository) -> None:
    """Revalidate at the data boundary, including direct dispatcher calls."""

    async def create(*, _context: ToolContext, **arguments: Any) -> dict:
        proposal = CreateArguments.model_validate(arguments)
        if proposal.action != "create":
            raise ValueError("Unsupported write action")
        return store.create(
            proposal.ticket_type,
            proposal.priority,
            proposal.summary,
            proposal.details,
            _context.user_id,
        )

    async def query(*, _context: ToolContext, **arguments: Any) -> dict:
        parsed = QueryArguments.model_validate(arguments)
        # Reuse the existing ID constraints without accepting a model-owned identity.
        TicketAction(action="query", ticket_id=parsed.ticket_id)
        return store.query(parsed.ticket_id, _context.user_id).model_dump(mode="json")

    for name, description, schema, handler, read_only in [
        ("ticket_create", "创建客服工单", CreateArguments.model_json_schema(), create, False),
        (
            "ticket_query",
            "查询当前调用者自己的工单",
            QueryArguments.model_json_schema(),
            query,
            True,
        ),
    ]:
        server.register_tool(
            ToolDefinition(
                name=name,
                description=description,
                input_schema=schema,
                handler=handler,
                category="ticket",
                requires_auth=True,
                read_only=read_only,
            )
        )


class TicketToolError(RuntimeError):
    """No automatic retry: a transport failure may have an unknown write outcome."""


class TicketToolClient:
    def __init__(self, server: MCPToolServer):
        self.server = server

    async def _call(self, name: str, arguments: dict, user_id: str) -> Any:
        request_id = uuid.uuid4().hex
        try:
            context = ToolContext(user_id=user_id)
            reply = await self.server.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": request_id,
                    "method": "tools/call",
                    "params": {"name": name, "arguments": arguments},
                },
                context=context,
            )
            if reply.get("jsonrpc") != "2.0" or reply.get("id") != request_id or "error" in reply:
                raise TicketToolError("Invalid tool response")
            body = reply["result"]
            if body.get("success") is not True:
                raise TicketToolError("Ticket tool failed")
            return body["result"]
        except Exception as exc:
            # Never include arbitrary dependency exception text or payloads in replies.
            raise TicketToolError("Ticket tool failed; outcome may be unknown") from exc

    async def create(self, proposal: TicketAction, user_id: str) -> dict:
        proposal = TicketAction.model_validate(proposal)
        if proposal.action != "create":
            raise ValueError("Only explicit create proposals can write")
        result = await self._call("ticket_create", proposal.model_dump(mode="json"), user_id)
        # Do not fabricate a successful ticket on a malformed tool response.
        required = {"ticket_id", "type", "priority", "summary", "created_at", "user_id"}
        if (
            not isinstance(result, dict)
            or not required <= result.keys()
            or result.get("user_id") != user_id
            or any(not isinstance(result[key], str) for key in required)
        ):
            raise TicketToolError("Invalid ticket create response")
        return result

    async def query(self, ticket_id: str, user_id: str) -> TicketQueryResult:
        result = await self._call("ticket_query", {"ticket_id": ticket_id}, user_id)
        try:
            lookup = TicketQueryResult.model_validate(result)
            if lookup.ticket is not None:
                required = {"ticket_id", "status", "type", "summary", "created_at", "updated_at"}
                if (
                    lookup.ticket.get("user_id") != user_id
                    or lookup.ticket.get("ticket_id") != ticket_id
                    or not required <= lookup.ticket.keys()
                    or any(not isinstance(lookup.ticket[key], str) for key in required)
                ):
                    raise TicketToolError("Invalid authorized ticket response")
            return lookup
        except (ValidationError, TypeError) as exc:
            raise TicketToolError("Invalid ticket query response") from exc


def create_ticket_client(store: TicketStore | None = None) -> TicketToolClient:
    server = MCPToolServer()
    register_ticket_tools(server, store if store is not None else TicketStore())
    return TicketToolClient(server)
