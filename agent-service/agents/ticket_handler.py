"""Ticket proposals are validated before execution through the local MCP tool client."""

from __future__ import annotations

from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

# Compatibility exports preserve the existing callers and fixture injection seam.
from mcp.ticket_contracts import (
    TicketAction,
    TicketActionResult,
    TicketActionStatus,
    validate_action_proposal,
)
from mcp.ticket_contracts import (
    TicketPriority as TicketPriority,
)
from mcp.ticket_contracts import (
    TicketQueryResult as TicketQueryResult,
)
from mcp.ticket_contracts import (
    TicketStatus as TicketStatus,
)
from mcp.ticket_store import TicketStore
from mcp.ticket_tools import TicketToolClient, TicketToolError, create_ticket_client
from memory.context import recent_conversation
from memory.entities import active_session_entities
from tracing.otel_config import trace_agent_call

TICKET_SYSTEM_PROMPT = """你是一个专业的工单处理Agent，负责处理客户的业务办理请求。

你的职责：
1. 分析用户需求，判断是否需要创建工单
2. 提取工单关键信息（类型、优先级、描述）
3. 创建工单并返回工单号
4. 查询现有工单状态

工单类型：
- refund: 退款申请
- claim: 理赔申请
- account_open: 开户申请
- account_change: 账户变更
- complaint: 投诉工单
- general: 通用工单

优先级判断规则：
- urgent: 资金安全、账户被盗
- high: 退款超时、理赔争议
- medium: 常规业务办理
- low: 信息咨询类

请以JSON格式返回工单信息：
{
    "action": "create|query|update",
    "ticket_type": "refund|claim|account_open|...",
    "priority": "low|medium|high|urgent",
    "summary": "工单摘要",
    "details": "详细描述"
}
"""


class TicketHandlerAgent:
    """工单处理Agent"""

    def __init__(
        self,
        llm: ChatOpenAI,
        ticket_store: TicketStore | None = None,
        *,
        tool_client: TicketToolClient | None = None,
    ):
        if ticket_store is not None and tool_client is not None:
            raise ValueError("Choose a repository fixture or tool client, not both")
        self.llm = llm
        self.tool_client = (
            tool_client
            if tool_client is not None
            else create_ticket_client(ticket_store if ticket_store is not None else TicketStore())
        )

    @trace_agent_call("ticket_analyze")
    async def analyze_request(
        self, user_message: str, *, recent_context: str = "", entity_context: str = ""
    ) -> TicketActionResult:
        """分析用户需求，提取工单信息"""
        messages = [
            SystemMessage(content=TICKET_SYSTEM_PROMPT),
            *([HumanMessage(content=recent_context)] if recent_context else []),
            *([HumanMessage(content=entity_context)] if entity_context else []),
            HumanMessage(content=f"Current request:\n{user_message}"),
        ]

        response = await self.llm.ainvoke(messages)

        # Dependency exceptions propagate; only proposal validation returns typed failure.
        return validate_action_proposal(response.content)

    @trace_agent_call("ticket_create")
    async def create_ticket(self, ticket_info: TicketAction, user_id: str) -> str:
        """创建工单"""
        ticket_info = TicketAction.model_validate(ticket_info)
        if ticket_info.action != "create":
            raise ValueError("Only a validated create action can create a ticket")
        ticket = await self.tool_client.create(ticket_info, user_id)

        priority_label = {"low": "普通", "medium": "中等", "high": "高", "urgent": "紧急"}.get(
            ticket["priority"], "中等"
        )

        return (
            f"工单已创建成功！\n\n"
            f"📋 工单号: {ticket['ticket_id']}\n"
            f"📝 类型: {ticket['type']}\n"
            f"⚡ 优先级: {priority_label}\n"
            f"📄 摘要: {ticket['summary']}\n"
            f"🕐 创建时间: {ticket['created_at']}\n\n"
            f"我们将尽快处理您的请求，请保存好工单号以便后续查询。"
        )

    @trace_agent_call("ticket_query")
    async def query_ticket(self, ticket_id: str, requesting_user_id: str) -> TicketActionResult:
        """查询工单状态"""
        try:
            lookup = await self.tool_client.query(ticket_id, requesting_user_id)
        except TicketToolError:
            return TicketActionResult(
                status=TicketActionStatus.TOOL_ERROR, message="工单服务暂时不可用，请稍后重试。"
            )
        if lookup.status == "forbidden":
            return TicketActionResult(
                status=TicketActionStatus.FORBIDDEN,
                message="您无权查询此工单。",
            )
        if lookup.status == "not_found":
            return TicketActionResult(
                status=TicketActionStatus.NOT_FOUND,
                message=f"未找到工单号 {ticket_id}，请确认工单号是否正确。",
            )
        ticket = lookup.ticket

        status_label = {
            "created": "已创建",
            "processing": "处理中",
            "pending_review": "待审核",
            "resolved": "已解决",
            "closed": "已关闭",
            "escalated": "已升级",
        }.get(ticket["status"], ticket["status"])

        message = (
            f"工单查询结果：\n\n"
            f"📋 工单号: {ticket['ticket_id']}\n"
            f"📊 状态: {status_label}\n"
            f"📝 类型: {ticket['type']}\n"
            f"📄 摘要: {ticket['summary']}\n"
            f"🕐 创建时间: {ticket['created_at']}\n"
            f"🔄 更新时间: {ticket['updated_at']}"
        )
        return TicketActionResult(status=TicketActionStatus.SUCCESS, message=message)

    @trace_agent_call("ticket_handler_process")
    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """作为Graph节点处理状态"""
        messages = state.get("messages", [])
        user_id = state.get("user_id", "anonymous")

        if not messages:
            return state

        last_message = messages[-1].content
        action_result = await self.analyze_request(
            last_message,
            recent_context=recent_conversation(state),
            entity_context=active_session_entities(state),
        )
        proposal = action_result.proposal

        if action_result.status != TicketActionStatus.SUCCESS:
            result = action_result.message
        elif proposal is not None and proposal.action == "query":
            action_result = await self.query_ticket(proposal.ticket_id, user_id)
            action_result = action_result.model_copy(update={"proposal": proposal})
            result = action_result.message
        elif proposal is not None and proposal.action == "create":
            try:
                result = await self.create_ticket(proposal, user_id)
            except TicketToolError:
                action_result = TicketActionResult(
                    status=TicketActionStatus.TOOL_ERROR,
                    message="工单服务暂时不可用，操作结果未知，请勿自动重复提交。",
                )
                result = action_result.message
        else:
            # Defensive terminal branch: never infer a create action from uncertainty.
            action_result = TicketActionResult(
                status=TicketActionStatus.UNSUPPORTED_ACTION,
                message="当前不支持此工单操作。",
            )
            result = action_result.message

        action_result = action_result.model_copy(update={"message": result})

        return {
            **state,
            # Keep the existing business reply string for Compliance/Synthesize compatibility.
            # This metadata is returned by the Agent; the unchanged Graph schema drops it.
            "ticket_action_result": action_result.model_dump(mode="json"),
            "sub_results": {
                **state.get("sub_results", {}),
                "ticket_handler": result,
            },
        }
