"""
FastAPI入口 — REST API + SSE流式Agent执行轨迹 + 前端静态页面

新增：
- POST /api/chat/stream
- 使用 Server-Sent Events 实时推送 Supervisor / 子Agent / Compliance / Synthesize 执行状态
- 保留原 POST /api/chat 作为非流式兼容接口
"""

from __future__ import annotations

import asyncio
import json
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any, AsyncGenerator

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agents.supervisor import create_supervisor_graph
from api.auth import Principal, authenticated_principal, get_auth_settings, session_for
from mcp.mcp_server import MCPToolServer, create_default_tools
from mcp.sqlite_ticket_store import SQLiteTicketStore
from mcp.ticket_tools import TicketToolClient, register_ticket_tools
from memory.long_term import LongTermMemory
from memory.short_term import ShortTermMemory
from memory.working_memory import WorkingMemory
from tracing.otel_config import AgentMetrics, init_tracer

load_dotenv()

working_memory = WorkingMemory()
short_term_memory = ShortTermMemory(redis_url=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
long_term_memory = LongTermMemory(
    index_path=os.getenv("FAISS_INDEX_PATH", "./vector_store/faiss_index")
)
mcp_server = create_default_tools(MCPToolServer())
metrics = AgentMetrics()
graph = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""

    global graph

    # Refuse to start an unauthenticated demo; provision credentials explicitly.
    get_auth_settings()

    # Durable API repository; setup failures abort startup rather than losing writes.
    ticket_path = os.getenv("TICKET_DB_PATH") or str(
        Path(__file__).resolve().parent.parent / ".local" / "tickets.sqlite3"
    )
    register_ticket_tools(mcp_server, SQLiteTicketStore(ticket_path))

    # 空字符串转成None，避免本地未启动OTLP Collector时误连。
    otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT") or None
    init_tracer(
        service_name=os.getenv("OTEL_SERVICE_NAME", "smart-cs-multi-agent"),
        otlp_endpoint=otlp_endpoint,
    )

    graph = create_supervisor_graph(
        working_memory=working_memory,
        short_term_memory=short_term_memory,
        long_term_memory=long_term_memory,
        ticket_tool_client=TicketToolClient(mcp_server),
    )

    # Demo知识库
    long_term_memory.add_document(
        content=(
            "我们的理财产品A年化收益率为3.5%-5.2%，投资期限为6个月至3年，"
            "最低投资金额10000元。注意：理财非存款，产品有风险，投资须谨慎。"
        ),
        source="product_faq.md",
    )
    long_term_memory.add_document(
        content=(
            "退款政策：用户在购买后7天内可申请无理由退款，超过7天需提供合理原因。"
            "退款将在3-5个工作日内原路退回。"
        ),
        source="refund_policy.md",
    )
    long_term_memory.add_document(
        content=(
            "开户流程：1.准备身份证原件 2.填写开户申请表 3.进行视频认证 "
            "4.设置交易密码 5.完成风险评估问卷。整个流程约需15-30分钟。"
        ),
        source="account_guide.md",
    )

    yield


app = FastAPI(
    title="智能客服多Agent系统",
    description="基于LangGraph的Supervisor编排多Agent智能客服系统",
    version="1.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── 前端静态页面 ───
BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

    @app.get("/", include_in_schema=False)
    async def frontend_home():
        return FileResponse(FRONTEND_DIR / "index.html")


# ─── API模型 ───


class ChatRequest(BaseModel):
    message: str
    # Deprecated compatibility field: it can only match the authenticated user.
    user_id: str | None = None
    session_id: str | None = None


class TraceStep(BaseModel):
    agent: str
    label: str
    status: str
    duration_ms: float
    detail: str | None = None
    error: str | None = None


class ChatResponse(BaseModel):
    response: str
    session_id: str
    intent: str
    compliance_passed: bool
    trace_steps: list[TraceStep]


# ─── Agent流式辅助函数 ───

NODE_TO_AGENT = {
    "hydrate_context": "hydrate_context",
    "intent_router": "intent_router",
    "intent_gate": "intent_gate",
    "clarification": "clarification",
    "supervisor_route": "supervisor",
    "knowledge_rag": "knowledge_rag",
    "ticket_handler": "ticket_handler",
    "compliance_check": "compliance_check",
    "synthesize": "synthesize",
}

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

AGENT_DETAILS = {
    "hydrate_context": "加载当前会话的有界历史上下文",
    "intent_router": "解析意图并提取结构化实体",
    "intent_gate": "验证当前轮意图决策",
    "clarification": "请用户补充具体业务需求",
    "supervisor": "基于已验证意图确认执行路由",
    "knowledge_rag": "检索知识库并生成回答",
    "ticket_handler": "创建、查询或处理客服工单",
    "compliance_check": "敏感内容与合规审查",
    "synthesize": "汇总最终响应",
}


def build_initial_state(
    request: ChatRequest, session_id: str, principal: Principal
) -> dict[str, Any]:
    from langchain_core.messages import HumanMessage

    return {
        "messages": [HumanMessage(content=request.message)],
        "user_id": principal.user_id,
        "session_id": session_id,
        "intent": "",
        "sub_results": {},
        "compliance_passed": True,
        "final_response": "",
        "current_agent": "",
        "retry_count": 0,
        "trace_steps": [],
    }


def sse(event: str, data: dict[str, Any]) -> str:
    """生成一条SSE消息。ensure_ascii=False保证中文直接输出。"""

    payload = json.dumps(data, ensure_ascii=False, default=str)
    return f"event: {event}\ndata: {payload}\n\n"


def find_trace_step(state: dict[str, Any], agent: str) -> dict[str, Any] | None:
    """从当前Graph状态中取某个Agent最新的一条trace。"""

    steps = state.get("trace_steps", [])
    if not isinstance(steps, list):
        return None

    for step in reversed(steps):
        if isinstance(step, dict) and step.get("agent") == agent:
            return step
    return None


def next_agent_after(node_name: str, state: dict[str, Any]) -> str | None:
    """根据当前刚完成的LangGraph节点，推导下一个实际执行节点。"""

    if node_name == "hydrate_context":
        return "intent_router"

    if node_name == "intent_router":
        return "intent_gate"

    if node_name == "intent_gate":
        from agents.supervisor import route_after_intent_gate

        return NODE_TO_AGENT[route_after_intent_gate(state)]

    if node_name == "supervisor_route":
        intent = state.get("route_target")
        route_map = {
            "knowledge_rag": "knowledge_rag",
            "ticket_handler": "ticket_handler",
            "compliance_checker": "compliance_check",
        }
        return route_map.get(intent)

    if node_name in {"knowledge_rag", "ticket_handler"}:
        return "compliance_check"

    if node_name == "compliance_check":
        return "synthesize"

    return None


def running_step(agent: str, detail: str | None = None) -> dict[str, Any]:
    return {
        "agent": agent,
        "label": AGENT_LABELS.get(agent, agent),
        "status": "running",
        "duration_ms": 0,
        "detail": detail or AGENT_DETAILS.get(agent, "Agent节点执行中"),
    }


# ─── 非流式兼容接口 ───


@app.post("/api/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest, principal: Annotated[Principal, Depends(authenticated_principal)]
):
    """原有主聊天接口：请求完成后一次性返回最终结果与真实trace_steps。"""

    session_id = session_for(principal, request.session_id, request.user_id)

    if graph is None:
        raise HTTPException(status_code=503, detail="系统初始化中")

    receipt = await short_term_memory.add_message(session_id, "user", request.message)

    initial_state = build_initial_state(request, session_id, principal)
    initial_state["current_message_id"] = receipt
    config = {"configurable": {"thread_id": session_id}}

    try:
        result = await graph.ainvoke(initial_state, config=config)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"处理失败: {str(exc)}") from exc

    final_response = result.get("final_response", "系统处理异常，请稍后重试")
    await short_term_memory.add_message(session_id, "assistant", final_response)

    return ChatResponse(
        response=final_response,
        session_id=session_id,
        # Legacy API display field; unknown does not authorize any Graph route.
        intent=result.get("intent") or "unknown",
        compliance_passed=result.get("compliance_passed", True),
        trace_steps=result.get("trace_steps", []),
    )


# ─── SSE流式接口 ───


@app.post("/api/chat/stream")
async def chat_stream(
    request: ChatRequest,
    http_request: Request,
    principal: Annotated[Principal, Depends(authenticated_principal)],
):
    """
    SSE流式聊天接口。

    事件顺序示例：
      session -> trace(running/completed: hydrate_context)
      -> trace(running: intent_router)
      -> trace(completed: intent_router)
      -> trace(running/completed: intent_gate)
      -> clarification -> result -> done (invalid decision)
      or -> trace(running: supervisor)
      -> trace(completed: supervisor)
      -> state(intent)
      -> trace(running: knowledge_rag)
      -> trace(completed: knowledge_rag)
      -> trace(running: compliance_check)
      -> trace(completed: compliance_check)
      -> state(compliance)
      -> trace(running: synthesize)
      -> trace(completed: synthesize)
      -> result -> done

    浏览器端因为这里是POST请求，不能直接使用EventSource，
    前端使用 fetch + ReadableStream 解析 text/event-stream。
    """

    session_id = session_for(principal, request.session_id, request.user_id)

    if graph is None:
        raise HTTPException(status_code=503, detail="系统初始化中")

    initial_state = build_initial_state(request, session_id, principal)
    config = {"configurable": {"thread_id": session_id}}

    async def event_generator() -> AsyncGenerator[str, None]:
        started_at = time.perf_counter()
        final_state: dict[str, Any] = dict(initial_state)
        assistant_saved = False

        try:
            # 用户消息只写入一次短期记忆。
            receipt = await short_term_memory.add_message(session_id, "user", request.message)
            initial_state["current_message_id"] = receipt

            yield sse("session", {"session_id": session_id})
            yield sse("trace", running_step("hydrate_context"))

            # stream_mode="updates" 会在每个LangGraph节点完成后立即产出该节点更新。
            async for update in graph.astream(
                initial_state,
                config=config,
                stream_mode="updates",
            ):
                if await http_request.is_disconnected():
                    return

                if not isinstance(update, dict):
                    continue

                for node_name, node_state in update.items():
                    if node_name.startswith("__"):
                        continue
                    if not isinstance(node_state, dict):
                        continue

                    # 当前项目每个节点返回完整/近完整state；合并可兼容partial state。
                    final_state = {**final_state, **node_state}

                    agent = NODE_TO_AGENT.get(node_name)
                    if not agent:
                        continue

                    completed = find_trace_step(final_state, agent)
                    if completed:
                        yield sse("trace", completed)
                    else:
                        # 理论上trace包装器会提供completed记录；这里作为兜底。
                        yield sse(
                            "trace",
                            {
                                "agent": agent,
                                "label": AGENT_LABELS.get(agent, agent),
                                "status": "completed",
                                "duration_ms": 0,
                                "detail": AGENT_DETAILS.get(agent),
                            },
                        )

                    if node_name == "supervisor_route":
                        yield sse(
                            "state",
                            {
                                "intent": final_state.get("intent") or "unknown",
                                "session_id": session_id,
                            },
                        )

                    if node_name == "compliance_check":
                        yield sse(
                            "state",
                            {
                                "compliance_passed": final_state.get("compliance_passed", True),
                                "session_id": session_id,
                            },
                        )

                    next_agent = next_agent_after(node_name, final_state)
                    if next_agent:
                        yield sse("trace", running_step(next_agent))

                    # 主动让出事件循环，确保浏览器尽快收到上面的SSE chunk。
                    await asyncio.sleep(0)

            final_response = final_state.get("final_response", "系统处理异常，请稍后重试")
            await short_term_memory.add_message(session_id, "assistant", final_response)
            assistant_saved = True

            total_duration_ms = round((time.perf_counter() - started_at) * 1000, 2)

            yield sse(
                "result",
                {
                    "response": final_response,
                    "session_id": session_id,
                    "intent": final_state.get("intent") or "unknown",
                    "compliance_passed": final_state.get("compliance_passed", True),
                    "trace_steps": final_state.get("trace_steps", []),
                    "total_duration_ms": total_duration_ms,
                },
            )
            yield sse("done", {"ok": True})

        except asyncio.CancelledError:
            # 浏览器中断连接时不要当成系统错误打印。
            raise
        except Exception as exc:
            total_duration_ms = round((time.perf_counter() - started_at) * 1000, 2)

            yield sse(
                "error",
                {
                    "message": str(exc),
                    "session_id": session_id,
                    "total_duration_ms": total_duration_ms,
                },
            )
            yield sse("done", {"ok": False})
        finally:
            # 保留变量是为了调试时明确看到是否已经持久化最终assistant消息。
            _ = assistant_saved

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            # 使用Nginx反代时关闭响应缓冲，否则SSE可能被攒到最后才一次性发出。
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/history/{session_id}")
async def get_history(
    session_id: str, principal: Annotated[Principal, Depends(authenticated_principal)]
):
    """获取对话历史"""

    session_for(principal, session_id)
    history = await short_term_memory.get_history(session_id)
    return {"session_id": session_id, "messages": history}


@app.get("/api/tools")
async def list_tools(principal: Annotated[Principal, Depends(authenticated_principal)]):
    """MCP工具发现接口"""

    return {"tools": mcp_server.list_tools()}


@app.post("/api/tools/call")
async def call_tool(
    request: dict, principal: Annotated[Principal, Depends(authenticated_principal)]
):
    """MCP工具调用接口"""

    result = await mcp_server.call_tool(
        name=request.get("name", ""),
        arguments=request.get("arguments", {}),
    )
    return {
        "success": result.success,
        "result": result.result,
        "error": result.error,
        "duration_ms": result.duration_ms,
    }


@app.get("/api/metrics")
async def get_metrics(principal: Annotated[Principal, Depends(authenticated_principal)]):
    """获取系统指标"""

    return {
        "agent_metrics": metrics.get_summary(),
        "tool_call_log": mcp_server.get_call_log(last_n=20),
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.2.0", "sse": True}


@app.get("/api/me")
async def current_user(principal: Annotated[Principal, Depends(authenticated_principal)]):
    return {"user_id": principal.user_id}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "api.main:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        reload=True,
    )
