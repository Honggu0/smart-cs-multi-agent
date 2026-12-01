"""Shared ticket action and result contracts; validation never grants authorization."""

from __future__ import annotations

import json
from enum import Enum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator


class TicketStatus(str, Enum):
    CREATED = "created"
    PROCESSING = "processing"
    PENDING_REVIEW = "pending_review"
    RESOLVED = "resolved"
    CLOSED = "closed"
    ESCALATED = "escalated"


class TicketPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class TicketAction(BaseModel):
    """Validated proposal only; it does not confer ownership or authorization."""

    model_config = ConfigDict(
        strict=True, extra="forbid", frozen=True, revalidate_instances="always"
    )
    action: Literal["create", "query", "update"]
    ticket_id: str | None = None
    ticket_type: str = "general"
    priority: Literal["low", "medium", "high", "urgent"] = "medium"
    summary: str | None = None
    details: str | None = None

    @field_validator("ticket_id", "ticket_type", "summary", "details")
    @classmethod
    def nonblank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Field must not be blank")
        return value

    @field_validator("ticket_id")
    @classmethod
    def valid_ticket_id(cls, value: str | None) -> str | None:
        if value is not None and any(
            character.isspace() or ord(character) < 32 for character in value
        ):
            raise ValueError("ticket_id must not contain whitespace or control characters")
        return value

    @model_validator(mode="after")
    def action_requirements(self) -> TicketAction:
        if self.action == "create" and (self.summary is None or self.details is None):
            raise ValueError("create requires summary and details")
        if self.action == "query" and self.ticket_id is None:
            raise ValueError("query requires ticket_id")
        return self


class TicketActionStatus(str, Enum):
    SUCCESS = "success"
    INVALID_ACTION = "invalid_action"
    UNSUPPORTED_ACTION = "unsupported_action"
    INSUFFICIENT_CONTEXT = "insufficient_context"
    FORBIDDEN = "forbidden"
    NOT_FOUND = "not_found"
    TOOL_ERROR = "tool_error"


class TicketActionResult(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    status: TicketActionStatus
    message: str
    proposal: TicketAction | None = None
    missing_fields: list[str] = Field(default_factory=list)


class TicketQueryResult(BaseModel):
    """Only successful, owner-authorized lookups can carry ticket data."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    status: Literal["success", "forbidden", "not_found"]
    ticket: dict[str, Any] | None = None

    @model_validator(mode="after")
    def authorized_payload_only(self) -> TicketQueryResult:
        if (self.status == "success") != (self.ticket is not None):
            raise ValueError("Only a successful lookup may contain ticket data")
        return self


def validate_action_proposal(content: Any) -> TicketActionResult:
    """No repair/fallback action: malformed or unsupported proposals cannot authorize writes."""
    invalid = TicketActionResult(
        status=TicketActionStatus.INVALID_ACTION,
        message="无法验证工单操作信息，请补充明确的操作、摘要和详细描述。",
    )
    if not isinstance(content, str):
        return invalid

    def unique_fields(pairs):
        parsed = {}
        for key, value in pairs:
            if key in parsed:
                raise ValueError("Duplicate JSON field")
            parsed[key] = value
        return parsed

    try:
        raw = json.loads(content, object_pairs_hook=unique_fields)
    except ValueError:
        return invalid
    if not isinstance(raw, dict) or not isinstance(raw.get("action"), str):
        return invalid
    if raw["action"] not in {"create", "query"}:
        return TicketActionResult(
            status=TicketActionStatus.UNSUPPORTED_ACTION,
            message="当前不支持此工单操作，请选择创建或查询工单。",
        )
    if raw["action"] == "query" and (
        raw.get("ticket_id") is None
        or isinstance(raw["ticket_id"], str)
        and not raw["ticket_id"].strip()
    ):
        return TicketActionResult(
            status=TicketActionStatus.INSUFFICIENT_CONTEXT,
            message="查询工单需要提供 ticket_id（工单号），请补充后重试。",
            missing_fields=["ticket_id"],
        )
    try:
        proposal = TicketAction.model_validate(raw)
    except ValidationError:
        return invalid
    return TicketActionResult(status=TicketActionStatus.SUCCESS, message="", proposal=proposal)
