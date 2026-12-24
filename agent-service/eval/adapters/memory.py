import json
from unittest.mock import patch

from agents.supervisor import SupervisorNode, create_supervisor_graph
from eval.adapters.common import initial_state, state_snapshot
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import RecordingRedis, StaticRetriever
from eval.schemas import Case, Observation
from memory.short_term import ShortTermMemory
from memory.working_memory import WorkingMemory


async def execute(case: Case) -> Observation:
    inputs = case.inputs
    if inputs.get("fallback_ttl"):
        memory = ShortTermMemory(ttl_seconds=0)
        # Only force the unavailable Redis boundary; real fallback implementation runs.
        with patch("memory.short_term.aioredis", None):
            await memory.add_message("fixture-session", "user", "fixture retained message")
            history = await memory.get_history("fixture-session")
        return Observation(observed={"history_count": len(history)}, raw={"history": history})

    route = inputs.get("route", "ticket_handler")
    first_message = "fixture first-round order marker"
    second_message = "fixture second-round reference"
    redis_marker = "fixture redis-only order marker"
    short = ShortTermMemory()
    redis = RecordingRedis()
    short._redis = redis
    await short.add_message("fixture-session", "user", redis_marker)
    safe = '{"passed": true, "risk_level": "low"}'
    if route == "ticket_handler":
        business = [json.dumps({"action": "query", "ticket_id": "fixture-missing"})]
    elif route == "knowledge_rag":
        business = ["fixture rewritten query", "0", "fixture generated answer"]
    else:
        raise ValueError("Unsupported engineering memory route")
    supervisor_uses_llm = getattr(SupervisorNode, "uses_llm_for_routing", True)
    turn_script = ([route] if supervisor_uses_llm else []) + [*business, safe]
    llm = FakeLLM(turn_script * 2)
    retriever = StaticRetriever()
    supervisor_inputs = []
    original_policy = SupervisorNode.route_decision

    async def capture_policy_input(self, state):
        supervisor_inputs.append([m.content for m in state["messages"]])
        return await original_policy(self, state)

    with patch.object(SupervisorNode, "route_decision", capture_policy_input):
        graph = create_supervisor_graph(
            llm=llm,
            working_memory=WorkingMemory(),
            short_term_memory=short,
            long_term_memory=retriever,
            enable_checkpointing=True,
        )
        # Keep legacy business/Compliance outputs; satisfy only the new Intent call protocol.
        integrated = "intent_router" in graph.get_graph().nodes
        if integrated:
            turn_script = [intent_output(route), *turn_script]
            llm._outputs = turn_script * 2
        config = {"configurable": {"thread_id": "fixture-session"}}
        first = await graph.ainvoke(initial_state(first_message), config=config)
        second = await graph.ainvoke(initial_state(second_message), config=config)
    llm.assert_consumed()
    second_calls = llm.calls[len(turn_script) :]
    supervisor_index = 1 if integrated else 0
    supervisor_messages = second_calls[supervisor_index]["messages"] if supervisor_uses_llm else []
    business_messages = [
        m
        for call in second_calls[supervisor_index + int(supervisor_uses_llm) : -1]
        for m in call["messages"]
    ]
    all_contents = [m["content"] for call in llm.calls for m in call["messages"]]
    return Observation(
        observed={
            "message_counts": [len(first["messages"]), len(second["messages"])],
            "second_message_types": [message.type for message in second["messages"]],
            "second_human_messages": [
                message.content for message in second["messages"] if message.type == "human"
            ],
            "supervisor_sees_first_turn": any(
                first_message in m["content"] for m in supervisor_messages
            ),
            "supervisor_context_has_first_turn": first_message in supervisor_inputs[1],
            "business_sees_first_turn": any(
                first_message in m["content"] for m in business_messages
            ),
            "business_sees_latest_turn": any(
                second_message in m["content"] for m in business_messages
            ),
            "redis_read_count": sum(op["operation"] == "lrange" for op in redis.operations),
            "redis_marker_in_prompt": any(redis_marker in content for content in all_contents),
            "redis_marker_in_state": any(redis_marker in m.content for m in second["messages"]),
            "retry_count": second["retry_count"],
            "node_order": [
                [step["agent"] for step in result["trace_steps"]] for result in [first, second]
            ],
            "intent_status": second.get("intent_result", {}).get("status"),
            "route_target": second.get("route_target"),
            "llm_call_counts": [len(turn_script), len(turn_script)],
        },
        raw={
            "llm_calls": llm.calls,
            "supervisor_inputs": supervisor_inputs,
            "first_state": state_snapshot(first),
            "second_state": state_snapshot(second),
            "retrieval_calls": retriever.calls,
            "redis_operations": redis.operations,
            "redis_rows": redis.rows,
            "graph_edges": [
                {"source": edge.source, "target": edge.target, "conditional": edge.conditional}
                for edge in graph.get_graph().edges
            ],
        },
    )
