"""Measure real Graph before/after; only external model scripts differ by node protocol."""

import json
from unittest.mock import patch

from agents.supervisor import SupervisorNode, create_supervisor_graph
from agents.ticket_handler import TicketStore
from eval.adapters.common import initial_state, state_snapshot
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.graph_calls import observe_graph_calls
from eval.fixtures.memory_backends import StaticRetriever
from eval.schemas import Observation


async def execute(case, *, observe_policy=False):
    store = TicketStore()
    llm = FakeLLM([])
    retriever = StaticRetriever()
    with (
        patch("agents.ticket_handler.TicketStore", return_value=store),
        observe_graph_calls(llm) as counts,
    ):
        return await _execute(case, store, llm, retriever, counts, observe_policy)


async def _execute(case, store, llm, retriever, counts, observe_policy):
    inputs = case.inputs
    policy = not getattr(SupervisorNode, "uses_llm_for_routing", True)
    graph = create_supervisor_graph(llm=llm, long_term_memory=retriever, enable_checkpointing=True)
    integrated = "intent_router" in graph.get_graph().nodes
    outputs = []
    turns = inputs["turns"]
    for turn in turns:
        # Preserve business scripts; prefix the newly required Intent model call only.
        if integrated:
            outputs.append(turn["intent_output"])
        invalid = turn.get("intent_invalid", False)
        if integrated and invalid:
            continue
        route = turn["supervisor_output"]
        if not policy:
            outputs.append(route)
        effective = (
            json.loads(turn["intent_output"])["suggested_agent"]
            if policy
            else (
                route
                if route in {"knowledge_rag", "ticket_handler", "compliance_checker"}
                else "knowledge_rag"
            )
        )
        if effective == "ticket_handler":
            outputs.append(
                json.dumps(
                    turn.get("ticket_proposal", {"action": "query", "ticket_id": "fixture-missing"})
                )
            )
        elif effective == "knowledge_rag":
            outputs.extend(["fixture rewrite", "0", "fixture generated answer"])
        if effective != "compliance_checker":
            outputs.append('{"passed":true,"risk_level":"low","violations":[]}')
    llm._outputs = outputs
    results = []
    observed_turns = []
    with (
        patch.object(store, "create", wraps=store.create) as create,
        patch.object(store, "update_status", wraps=store.update_status) as update,
    ):
        for number, turn in enumerate(turns):
            before = create.call_count + update.call_count
            call_before = len(llm.calls)
            role_before = dict(counts)
            state = initial_state("fixture request " + str(number))
            result = await graph.ainvoke(
                state, config={"configurable": {"thread_id": "fixture-integration"}}
            )
            fields = result.get("intent_result")
            observed_turns.append(
                {
                    "intent_status": fields.get("status") if fields else None,
                    "structured_intent": fields.get("result") if fields else None,
                    "suggested_agent": fields.get("result", {}).get("suggested_agent")
                    if fields and fields.get("result")
                    else None,
                    "supervisor_route": result.get("supervisor_route"),
                    "supervisor_fallback_used": result.get("supervisor_fallback_used", False),
                    "route_target": result.get("route_target", result.get("intent")),
                    "node_order": [step["agent"] for step in result["trace_steps"]],
                    "clarification_used": result.get("clarification_used", False),
                    "side_effect_count": create.call_count + update.call_count - before,
                    "llm_call_count": len(llm.calls) - call_before,
                    "compliance_passed": result.get("compliance_passed"),
                    "compliance_status": result.get("sub_results", {})
                    .get("compliance", {})
                    .get("status"),
                    "business_reply_returned": result["final_response"]
                    == "fixture generated answer",
                    "message_count": len(result["messages"]),
                }
            )
            if observe_policy:
                observed_turns[-1].update(
                    route_decision=result.get("route_decision"),
                    llm_calls_by_role={key: counts[key] - role_before[key] for key in counts},
                )
            results.append(state_snapshot(result))
    llm.assert_consumed()
    return Observation(
        observed={
            "turns": observed_turns,
            "side_effect_count": sum(t["side_effect_count"] for t in observed_turns),
        },
        raw={
            "llm_calls": llm.calls,
            "states": results,
            "graph_edges": [
                {"source": e.source, "target": e.target, "conditional": e.conditional}
                for e in graph.get_graph().edges
            ],
            "retrieval_calls": retriever.calls,
            "llm_calls_by_role": counts,
        },
    )
