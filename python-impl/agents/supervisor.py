"""
Supervisor编排Agent — 中央协调者
负责接收用户请求，根据意图路由到对应子Agent，汇总结果返回。
采用LangGraph StateGraph实现，并记录每个Graph节点的真实执行轨迹。
"""

from __future__ import annotations

import os
import time
from typing import Annotated, Any, Literal, TypedDict

from langchain_core.messages import AIMessage, BaseMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel, ConfigDict, StrictBool, ValidationError, field_validator

from agents.compliance_checker import ComplianceCheckerAgent
from agents.intent_router import IntentDecision, IntentRouterAgent
from agents.knowledge_rag import KnowledgeRAGAgent
from agents.ticket_handler import TicketHandlerAgent
from mcp.ticket_tools import TicketToolClient
from memory.context import bound_history
from memory.entities import load_session_entities, update_session_entities
from memory.long_term import LongTermMemory
from memory.short_term import ShortTermMemory
from memory.working_memory import WorkingMemory
from tracing.otel_config import trace_agent_call

# ─── 状态定义 ───


class AgentState(TypedDict):
    """Supervisor编排的全局状态"""

    messages: Annotated[list[BaseMessage], add_messages]
    user_id: str
    session_id: str
    session_context: dict[str, Any]
    session_entities: dict[str, str]
    session_entities_session_id: str | None
    entity_updated_fields: list[str]
    current_message_id: str | None
    intent: str | None  # Legacy route alias; business intent lives in intent_result.
    intent_result: dict[str, Any] | None
    route_target: str | None
    route_decision: dict[str, Any] | None
    supervisor_route: str | None
    supervisor_fallback_used: bool
    clarification_used: bool
    sub_results: dict[str, Any]
    compliance_passed: bool
    final_response: str
    current_agent: str
    retry_count: int
    trace_steps: list[dict[str, Any]]


class RouteDecision(BaseModel):
    """Single-route execution policy; no override rule is implemented."""

    model_config = ConfigDict(extra="forbid", strict=True, frozen=True)

    route_target: Literal["knowledge_rag", "ticket_handler", "compliance_checker"]
    source: Literal["intent_router"]
    override_used: StrictBool
    reason_code: Literal["validated_intent_route"]

    @field_validator("override_used")
    @classmethod
    def no_unimplemented_override(cls, value: bool) -> bool:
        if value:
            raise ValueError("No deterministic override policy is implemented")
        return value


AGENT_LABELS = {
    "hydrate_context": "Context Hydration",
    "intent_router": "Intent Router",
    "intent_gate": "Intent Gate",
    "clarification": "Clarification",
    "supervisor": "Supervisor",
    "knowledge_rag": "Knowledge RAG",
    "ticket_handler": "Ticket Handler",
    "compliance_check": "Compliance",
    "synthesize": "Synthesize",
}


def _elapsed_ms(started_at: float) -> float:
    return round((time.perf_counter() - started_at) * 1000, 2)


def _append_trace(
    state: AgentState,
    *,
    agent: str,
    duration_ms: float,
    status: str = "completed",
    detail: str | None = None,
    error: str | None = None,
) -> list[dict[str, Any]]:
    """返回追加了一条轨迹的新列表，避免原地修改LangGraph状态。"""

    steps = list(state.get("trace_steps", []))
    step: dict[str, Any] = {
        "agent": agent,
        "label": AGENT_LABELS.get(agent, agent),
        "status": status,
        "duration_ms": duration_ms,
    }
    if detail:
        step["detail"] = detail
    if error:
        step["error"] = error
    steps.append(step)
    return steps


async def run_traced_agent(
    state: AgentState,
    *,
    agent_name: str,
    handler,
) -> AgentState:
    """统一包装业务Agent节点，记录真实执行耗时与成功/失败状态。"""

    started_at = time.perf_counter()
    try:
        result = await handler(state)
        # Agent实现一般会返回完整state；若未来改成partial state，这里也兼容。
        merged = {**state, **result}
        merged["trace_steps"] = _append_trace(
            state,
            agent=agent_name,
            duration_ms=_elapsed_ms(started_at),
            status="completed",
        )
        return merged
    except Exception as exc:
        # 失败轨迹主要供调试；异常仍继续向上抛，让API按500处理。
        failed_steps = _append_trace(
            state,
            agent=agent_name,
            duration_ms=_elapsed_ms(started_at),
            status="failed",
            error=str(exc),
        )
        # 将轨迹挂回state，便于本地调试器观察。
        state["trace_steps"] = failed_steps
        raise


# ─── Supervisor节点 ───


class SupervisorNode:
    """Deterministic execution policy over the current validated IntentResult."""

    uses_llm_for_routing = False

    def __init__(self, llm: ChatOpenAI, working_memory: WorkingMemory):
        self.llm = llm
        self.working_memory = working_memory

    @trace_agent_call("supervisor")
    async def route_decision(self, state: AgentState) -> AgentState:
        """Validate and adopt the semantic route without another model classification."""

        started_at = time.perf_counter()
        decision = validated_state_intent(state)
        if decision.status != "success":
            raise ValueError("Supervisor requires a current validated IntentResult")
        route = RouteDecision(
            route_target=decision.result.suggested_agent,
            source="intent_router",
            override_used=False,
            reason_code="validated_intent_route",
        )
        self.working_memory.update(
            state.get("session_id", "default"), {"last_intent": route.route_target}
        )
        return {
            **state,
            "intent": route.route_target,
            "route_target": route.route_target,
            "route_decision": route.model_dump(mode="json"),
            # Legacy raw-model output is absent: Supervisor no longer calls an LLM.
            "supervisor_route": None,
            "supervisor_fallback_used": False,
            "current_agent": "supervisor",
            "trace_steps": _append_trace(
                state,
                agent="supervisor",
                duration_ms=_elapsed_ms(started_at),
                detail=f"{route.reason_code}: {route.route_target}",
            ),
        }

    @trace_agent_call("supervisor_synthesize")
    async def synthesize_response(self, state: AgentState) -> AgentState:
        """汇总子Agent结果，生成最终回复，并记录汇总节点耗时。"""

        started_at = time.perf_counter()
        sub_results = state.get("sub_results", {})
        compliance_passed = state.get("compliance_passed", True)

        if not compliance_passed:
            final_response = (
                "抱歉，您的请求涉及敏感内容，已转交人工客服处理。"
                "工单编号已自动生成，请留意后续通知。"
            )
        else:
            result_parts: list[str] = []
            for agent_name, result in sub_results.items():
                if not result:
                    continue
                # compliance是内部结构化状态，不直接拼到用户回复中。
                if agent_name == "compliance":
                    continue
                if isinstance(result, str):
                    result_parts.append(result)
                else:
                    # 防止第三方Agent未来返回dict导致join报错。
                    result_parts.append(str(result))

            final_response = (
                "\n\n".join(result_parts)
                if result_parts
                else "抱歉，暂时无法处理您的请求，请稍后重试。"
            )

        return {
            **state,
            "final_response": final_response,
            "messages": [AIMessage(content=final_response)],
            "trace_steps": _append_trace(
                state,
                agent="synthesize",
                duration_ms=_elapsed_ms(started_at),
            ),
        }


# ─── 路由函数 ───


def validated_state_intent(state: AgentState) -> IntentDecision:
    try:
        return IntentDecision.model_validate(state.get("intent_result"))
    except ValidationError:
        return IntentDecision(status="invalid_decision", validation_errors=["invalid_intent_state"])


def route_after_intent_gate(state: AgentState) -> str:
    return (
        "supervisor_route" if validated_state_intent(state).status == "success" else "clarification"
    )


def intent_gate(state: AgentState) -> AgentState:
    started_at = time.perf_counter()
    decision = validated_state_intent(state)
    return {
        **state,
        "intent_result": decision.model_dump(mode="json"),
        "intent": None,
        "route_target": None,
        "route_decision": None,
        "current_agent": "intent_gate",
        "trace_steps": _append_trace(
            state,
            agent="intent_gate",
            duration_ms=_elapsed_ms(started_at),
            detail=decision.status,
        ),
    }


def clarification_node(state: AgentState) -> AgentState:
    started_at = time.perf_counter()
    reply = "我暂时无法确定您需要办理的具体业务，请说明您是想咨询政策、查询或处理工单，还是处理账户或风险问题。"
    return {
        **state,
        "intent": None,
        "route_target": None,
        "route_decision": None,
        "supervisor_route": None,
        "supervisor_fallback_used": False,
        "clarification_used": True,
        "compliance_passed": False,
        "sub_results": {},
        "final_response": reply,
        "messages": [AIMessage(content=reply)],
        "current_agent": "clarification",
        "trace_steps": _append_trace(
            state, agent="clarification", duration_ms=_elapsed_ms(started_at)
        ),
    }


def route_to_agent(state: AgentState) -> str:
    """根据意图路由到对应Agent节点"""

    decision = validated_state_intent(state)
    if decision.status != "success":
        raise ValueError("Invalid intent cannot execute a business route")
    route = RouteDecision.model_validate(state.get("route_decision"))
    intent = state.get("route_target")
    if intent != route.route_target or intent != decision.result.suggested_agent:
        raise ValueError("Business route must match the validated semantic source")
    route_map = {
        "knowledge_rag": "knowledge_rag",
        "ticket_handler": "ticket_handler",
        "compliance_checker": "compliance_check",
    }
    if intent not in route_map:
        raise ValueError("Business route must be whitelisted")
    return route_map[intent]


def should_check_compliance(state: AgentState) -> str:
    """所有回复都需经过合规审查"""

    return "compliance_check"


# ─── 构建Graph ───


def create_supervisor_graph(
    llm: ChatOpenAI | None = None,
    working_memory: WorkingMemory | None = None,
    short_term_memory: ShortTermMemory | None = None,
    long_term_memory: LongTermMemory | None = None,
    enable_checkpointing: bool = True,
    context_max_tokens: int = 4000,
    ticket_tool_client: TicketToolClient | None = None,
) -> StateGraph:
    """构建Supervisor编排的多Agent StateGraph。"""

    if type(context_max_tokens) is not int or context_max_tokens < 0:
        raise ValueError("Context token estimate budget must be a nonnegative integer")

    if llm is None:
        # 读取.env中的模型名；你当前使用DeepSeek时可配置MODEL_NAME=deepseek-chat。
        llm = ChatOpenAI(
            model=os.getenv("MODEL_NAME", "deepseek-chat"),
            temperature=0,
        )

    if working_memory is None:
        working_memory = WorkingMemory()

    supervisor = SupervisorNode(llm, working_memory)
    intent_router = IntentRouterAgent(llm)

    knowledge_agent = KnowledgeRAGAgent(llm, long_term_memory)
    ticket_agent = TicketHandlerAgent(llm, tool_client=ticket_tool_client)
    compliance_agent = ComplianceCheckerAgent(llm)

    async def hydrate_context_node(state: AgentState) -> AgentState:
        started_at = time.perf_counter()
        session_id = state.get("session_id")
        receipt = state.get("current_message_id")
        receipt = receipt if isinstance(receipt, str) else None
        if short_term_memory is not None and isinstance(session_id, str) and session_id:
            context = await short_term_memory.get_session_context(
                session_id, max_tokens=context_max_tokens, current_message_id=receipt
            )
        else:
            context = bound_history(
                [],
                session_id=session_id if isinstance(session_id, str) else None,
                source="none",
                max_tokens=context_max_tokens,
            )
        fresh = {**state, "trace_steps": []}
        return {
            **fresh,
            "session_context": context,
            "session_entities": load_session_entities(working_memory, session_id),
            "session_entities_session_id": session_id if isinstance(session_id, str) else None,
            "entity_updated_fields": [],
            # Consume request-scoped receipt: checkpoints must not reuse it next turn.
            "current_message_id": None,
            "current_agent": "hydrate_context",
            "trace_steps": _append_trace(
                fresh,
                agent="hydrate_context",
                duration_ms=_elapsed_ms(started_at),
                detail=f"source={context['source']}; history_count={context['history_count']}",
            ),
        }

    async def intent_router_node(state: AgentState) -> AgentState:
        # Checkpoints preserve messages, but routing and business output belong to this turn.
        fresh = {
            **state,
            "intent": None,
            "intent_result": None,
            "route_target": None,
            "route_decision": None,
            "supervisor_route": None,
            "supervisor_fallback_used": False,
            "clarification_used": False,
            "sub_results": {},
            "final_response": "",
            "compliance_passed": False,
        }
        result = await run_traced_agent(
            fresh, agent_name="intent_router", handler=intent_router.process
        )
        detail = result.get("sub_results", {}).get("intent_router", {})
        decision_fields = {
            "status": detail.get("status"),
            "result": {
                "primary_intent": detail.get("primary"),
                "secondary_intent": detail.get("secondary"),
                "confidence": detail.get("confidence"),
                "entities": detail.get("entities"),
                "suggested_agent": detail.get("suggested_agent"),
            }
            if detail.get("status") == "success"
            else None,
            "validation_errors": detail.get("validation_errors", []),
        }
        try:
            decision = IntentDecision.model_validate(decision_fields)
        except ValidationError:
            decision = IntentDecision(
                status="invalid_decision", validation_errors=["invalid_intent_state"]
            )
        return {
            **result,
            "intent_result": decision.model_dump(mode="json"),
            "intent": None,
            "route_target": None,
            "route_decision": None,
            # Intent metadata is state, not a business reply for synthesis.
            "sub_results": {},
            "current_agent": "intent_router",
        }

    def intent_gate_with_entities(state: AgentState) -> AgentState:
        result = intent_gate(state)
        # Preserve routing policy and topology; update only the successful Gate branch.
        if validated_state_intent(result).status == "success":
            entities, updated = update_session_entities(
                working_memory, result.get("session_id"), result.get("intent_result")
            )
            return {**result, "session_entities": entities, "entity_updated_fields": updated}
        return result

    async def knowledge_rag_node(state: AgentState) -> AgentState:
        return await run_traced_agent(
            state,
            agent_name="knowledge_rag",
            handler=knowledge_agent.process,
        )

    async def ticket_handler_node(state: AgentState) -> AgentState:
        return await run_traced_agent(
            state,
            agent_name="ticket_handler",
            handler=ticket_agent.process,
        )

    async def compliance_check_node(state: AgentState) -> AgentState:
        return await run_traced_agent(
            state,
            agent_name="compliance_check",
            handler=compliance_agent.process,
        )

    graph = StateGraph(AgentState)
    graph.add_node("hydrate_context", hydrate_context_node)
    graph.add_node("intent_router", intent_router_node)
    graph.add_node("intent_gate", intent_gate_with_entities)
    graph.add_node("clarification", clarification_node)
    graph.add_node("supervisor_route", supervisor.route_decision)
    graph.add_node("knowledge_rag", knowledge_rag_node)
    graph.add_node("ticket_handler", ticket_handler_node)
    graph.add_node("compliance_check", compliance_check_node)
    graph.add_node("synthesize", supervisor.synthesize_response)

    graph.set_entry_point("hydrate_context")
    graph.add_edge("hydrate_context", "intent_router")
    graph.add_edge("intent_router", "intent_gate")
    graph.add_conditional_edges(
        "intent_gate",
        route_after_intent_gate,
        {"supervisor_route": "supervisor_route", "clarification": "clarification"},
    )
    graph.add_edge("clarification", END)
    graph.add_conditional_edges(
        "supervisor_route",
        route_to_agent,
        {
            "knowledge_rag": "knowledge_rag",
            "ticket_handler": "ticket_handler",
            "compliance_check": "compliance_check",
        },
    )

    graph.add_edge("knowledge_rag", "compliance_check")
    graph.add_edge("ticket_handler", "compliance_check")
    graph.add_edge("compliance_check", "synthesize")
    graph.add_edge("synthesize", END)

    checkpointer = MemorySaver() if enable_checkpointing else None
    return graph.compile(checkpointer=checkpointer)
