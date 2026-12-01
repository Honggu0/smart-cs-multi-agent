"""Real Graph and ShortTermMemory with controlled Redis/model boundaries."""

from unittest.mock import patch

from langchain_core.messages import AIMessage, HumanMessage

from agents.supervisor import create_supervisor_graph
from agents.ticket_handler import TicketStore
from eval.adapters.common import initial_state, state_snapshot
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import RecordingRedis, StaticRetriever
from eval.schemas import Observation
from memory.short_term import ShortTermMemory


async def execute(case):
    inputs = case.inputs
    redis = RecordingRedis()
    short = ShortTermMemory(ttl_seconds=0 if inputs.get("fallback") else 1800)
    short._redis = None if inputs.get("fallback") else redis
    store = TicketStore()
    route = inputs.get("route", "ticket_handler")
    scripts = [intent_output(route)]
    if route == "ticket_handler":
        scripts.append('{"action":"query","ticket_id":"T123"}')
    else:
        scripts.extend(["fixture rewritten query", "0", "fixture generated answer"])
    scripts.append('{"passed":true,"risk_level":"low","violations":[]}')
    llm = FakeLLM(scripts)
    session = inputs.get("session_id", "fixture-session")
    current = inputs["current"]
    with (
        patch("memory.short_term.aioredis", None),
        patch("agents.ticket_handler.TicketStore", return_value=store),
    ):
        for message in inputs.get("history", []):
            await short.add_message(
                message.get("session_id", session), message["role"], message["content"]
            )
        receipt = None
        if inputs.get("persist_current", True):
            receipt = await short.add_message(session, "user", current)
        state = initial_state(current)
        state.update(session_id=session, current_message_id=receipt)
        if inputs.get("stale_context"):
            state["session_context"] = {
                "session_id": "session-A",
                "recent_messages": [{"role": "user", "content": "FOREIGN_CONTEXT"}],
            }
        # Recreate the graph after Redis writes: no prior checkpoint is required for recovery.
        graph = create_supervisor_graph(
            llm=llm, short_term_memory=short, long_term_memory=StaticRetriever()
        )
        if inputs.get("budget") is not None and "hydrate_context" in graph.get_graph().nodes:
            graph = create_supervisor_graph(
                llm=llm,
                short_term_memory=short,
                long_term_memory=StaticRetriever(),
                context_max_tokens=inputs["budget"],
            )
        config = {"configurable": {"thread_id": "fixture-hydration"}}
        if inputs.get("checkpoint_history"):
            old = [
                HumanMessage(content=m["content"])
                if m["role"] == "user"
                else AIMessage(content=m["content"])
                for m in inputs["history"]
                if m.get("session_id", session) == session
            ]
            graph.update_state(
                config, {**initial_state("unused"), "session_id": session, "messages": old}
            )
        with (
            patch.object(store, "create", wraps=store.create) as create,
            patch.object(store, "update_status", wraps=store.update_status) as update,
        ):
            result = await graph.ainvoke(state, config)
    llm.assert_consumed()
    context = result.get("session_context", {})
    prompt = llm.calls[1]["messages"]  # Ticket proposal or RAG rewrite.
    business_text = "\n".join(m["content"] for m in prompt)
    intent_text = "\n".join(m["content"] for m in llm.calls[0]["messages"])
    business_context = "\n".join(
        m["content"] for m in prompt if m["content"].startswith("Recent conversation")
    )
    intent_context = "\n".join(
        m["content"]
        for m in llm.calls[0]["messages"]
        if m["content"].startswith("Recent conversation")
    )
    marker = inputs.get("marker", "HISTORY_MARKER")
    recent = context.get("recent_messages", [])
    return Observation(
        observed={
            "redis_read_count": sum(op["operation"] == "lrange" for op in redis.operations),
            "hydrated_message_count": len(recent),
            "context_source": context.get("source"),
            "current_turn_occurrences": sum(
                m["content"].count(current)
                for m in prompt
                if not m["content"].startswith("Recent conversation")
            ),
            "cross_session_leak": "FOREIGN_CONTEXT" in business_text
            or "FOREIGN_CONTEXT" in intent_text,
            "business_prompt_history_visible": marker in business_context,
            "intent_prompt_history_visible": marker in intent_context,
            "business_context_marker_occurrences": business_context.count(marker),
            "history_marker_occurrences": business_text.count(marker),
            "context_truncated": context.get("context_truncated"),
            "current_turn_trimmed": context.get("current_turn_trimmed"),
            "recent_contents": [m["content"] for m in recent],
            "node_order": [step["agent"] for step in result["trace_steps"]],
            "side_effect_count": create.call_count + update.call_count,
            "llm_call_count": len(llm.calls),
        },
        raw={
            "llm_calls": llm.calls,
            "state": state_snapshot(result),
            "redis_operations": redis.operations,
            "fallback_rows": short._fallback_store,
            "redis_rows": redis.rows,
        },
    )
