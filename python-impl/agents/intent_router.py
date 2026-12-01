"""
意图路由Agent — 用户意图识别与分类
负责分析用户输入，识别出具体的业务意图，为Supervisor提供路由依据。
支持多级意图分类：一级意图(咨询/投诉/办理) -> 二级意图(具体业务)。
"""

from __future__ import annotations

import json
from enum import Enum
from typing import Any, Literal

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from memory.context import recent_conversation
from tracing.otel_config import trace_agent_call


class IntentCategory(str, Enum):
    """一级意图分类"""

    CONSULTATION = "consultation"  # 咨询类
    COMPLAINT = "complaint"  # 投诉类
    TRANSACTION = "transaction"  # 交易/办理类
    ACCOUNT = "account"  # 账户类
    COMPLIANCE = "compliance"  # 合规相关
    UNKNOWN = "unknown"


class IntentResult(BaseModel):
    """意图识别结果"""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True, allow_inf_nan=False)
    primary_intent: IntentCategory
    secondary_intent: str
    confidence: float = Field(ge=0.0, le=1.0)
    entities: dict[str, str | int | float | bool]
    suggested_agent: Literal["knowledge_rag", "ticket_handler", "compliance_checker"]

    @field_validator("primary_intent", mode="before")
    @classmethod
    def known_category(cls, value: Any) -> IntentCategory:
        if not isinstance(value, str):
            raise ValueError("primary_intent must be an enum string")
        return IntentCategory(value)

    @field_validator("secondary_intent")
    @classmethod
    def nonblank_secondary(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("secondary_intent must not be blank")
        return value

    @field_validator("confidence", mode="before")
    @classmethod
    def float_only(cls, value: Any) -> float:
        # Pydantic strict float also accepts int; explicitly disallow that conversion.
        if type(value) is not float:
            raise ValueError("confidence must be a float, not int, bool or string")
        return value


class IntentDecision(BaseModel):
    """Invalid output carries no routing recommendation; Graph policy is a later phase."""

    model_config = ConfigDict(strict=True, extra="forbid", frozen=True)
    status: Literal["success", "invalid_decision"]
    result: IntentResult | None = None
    validation_errors: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def coherent_result(self) -> IntentDecision:
        if (self.status == "success") != (self.result is not None):
            raise ValueError("Only success may carry a routing result")
        return self

    @property
    def suggested_agent(self) -> str | None:
        return self.result.suggested_agent if self.result is not None else None


def validate_intent_decision(content: Any) -> IntentDecision:
    """Use the same stdlib JSON duplicate-key check as the existing decision boundaries."""
    if not isinstance(content, str):
        return IntentDecision(status="invalid_decision", validation_errors=["invalid_content_type"])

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
        return IntentDecision(status="invalid_decision", validation_errors=["invalid_json"])
    try:
        result = IntentResult.model_validate(raw)
    except ValidationError as exc:
        # Store field paths and error codes only; do not echo untrusted inputs or PII.
        errors = [
            f"{'.'.join(map(str, error['loc']))}:{error['type']}"
            for error in exc.errors(include_input=False, include_context=False, include_url=False)
        ]
        return IntentDecision(status="invalid_decision", validation_errors=errors)
    return IntentDecision(status="success", result=result)


INTENT_SYSTEM_PROMPT = """你是一个专业的意图识别Agent，负责分析用户的客服消息。

请从以下维度分析用户意图：
1. 一级意图分类: consultation(咨询), complaint(投诉), transaction(交易办理), account(账户), compliance(合规)
2. 二级意图: 具体的业务子类型
3. 置信度: 0.0-1.0
4. 关键实体: 提取订单号、产品名、金额等关键信息
   当前请求明确提及的订单号使用 order_id，工单号使用 ticket_id，主题使用 current_topic，值为字符串。
   这三个字段只表示对话引用；本轮未明确提供时省略，不从历史猜测编号，不输出 ownership/permission/业务状态。
5. 建议路由: knowledge_rag(知识查询), ticket_handler(工单处理), compliance_checker(合规审查)

以JSON格式返回，示例：
{
    "primary_intent": "consultation",
    "secondary_intent": "product_inquiry",
    "confidence": 0.95,
    "entities": {"product": "理财产品A"},
    "suggested_agent": "knowledge_rag"
}

金融场景特殊规则：
- 涉及资金安全、账户异常、欺诈举报 → compliance_checker
- 涉及退款、理赔、开户 → ticket_handler
- 涉及产品咨询、利率查询、政策了解 → knowledge_rag
"""


class IntentRouterAgent:
    """意图路由Agent"""

    def __init__(self, llm: ChatOpenAI):
        self.llm = llm

    @trace_agent_call("intent_router")
    async def classify(self, user_message: str, *, recent_context: str = "") -> IntentDecision:
        """对用户消息进行意图分类"""
        messages = [
            SystemMessage(content=INTENT_SYSTEM_PROMPT),
            *([HumanMessage(content=recent_context)] if recent_context else []),
            HumanMessage(content=f"Current request:\n{user_message}"),
        ]

        response = await self.llm.ainvoke(messages)

        # Dependency failures propagate; only output validation produces typed invalid status.
        return validate_intent_decision(response.content)

    @trace_agent_call("intent_router_process")
    async def process(self, state: dict[str, Any]) -> dict[str, Any]:
        """作为Graph节点处理状态"""
        messages = state.get("messages", [])
        if not messages:
            return state

        last_message = messages[-1].content if messages else ""
        decision = await self.classify(last_message, recent_context=recent_conversation(state))
        intent_result = decision.result

        return {
            **state,
            "intent": decision.suggested_agent,
            "sub_results": {
                **state.get("sub_results", {}),
                "intent_router": {
                    "status": decision.status,
                    "primary": intent_result.primary_intent.value if intent_result else None,
                    "secondary": intent_result.secondary_intent if intent_result else None,
                    "confidence": intent_result.confidence if intent_result else None,
                    "entities": intent_result.entities if intent_result else None,
                    "suggested_agent": decision.suggested_agent,
                    "validation_errors": decision.validation_errors,
                },
            },
        }
