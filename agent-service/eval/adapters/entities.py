"""Scripted entity contracts on the real Graph; no extraction quality claim."""

import json
from contextlib import ExitStack
from unittest.mock import patch

import agents.supervisor as orchestration
from agents.ticket_handler import TicketHandlerAgent, TicketStore
from eval.adapters.common import initial_state, state_snapshot
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import RecordingRedis, StaticRetriever
from eval.schemas import Observation
from memory.short_term import ShortTermMemory
from memory.working_memory import WorkingMemory


async def execute(case):
    working = WorkingMemory()
    for session, values in case.inputs.get("seed_entities", {}).items():
        working.update(session, {"session_entities": values})
    short = ShortTermMemory()
    short._redis = RecordingRedis()
    store = TicketStore()
    seed = store.create("general", "medium", "OWNER_ONLY_SUMMARY", "OWNER_ONLY_DETAILS", "owner")
    store._tickets["T123"] = {**store._tickets.pop(seed["ticket_id"]), "ticket_id": "T123"}
    observations, raw = [], []
    for turn in case.inputs["turns"]:
        session = turn.get("session", "s")
        before = dict(working.get_context(session).get("session_entities", {}))
        route = turn.get("route", "ticket_handler")
        decision = json.loads(intent_output(route))
        decision["entities"] = turn.get("entities", {})
        invalid = turn.get("invalid_intent", False)
        script = ["not json" if invalid else json.dumps(decision)]
        if not invalid:
            script.extend(
                ['{"action":"query","ticket_id":"T123"}']
                if route == "ticket_handler"
                else ["fixture rewritten query", "0", "fixture generated answer"]
            )
            script.append('{"passed":true,"risk_level":"low","violations":[]}')
        llm = FakeLLM(script)
        updater_calls = []
        ticket_results = []
        real_process = TicketHandlerAgent.process

        async def capture_ticket(agent, state):
            result = await real_process(agent, state)
            ticket_results.append(result)
            return result

        with ExitStack() as patches:
            patches.enter_context(patch("agents.ticket_handler.TicketStore", return_value=store))
            patches.enter_context(patch.object(TicketHandlerAgent, "process", capture_ticket))
            create = patches.enter_context(patch.object(store, "create", wraps=store.create))
            update = patches.enter_context(
                patch.object(store, "update_status", wraps=store.update_status)
            )
            if hasattr(orchestration, "update_session_entities"):
                real_update = orchestration.update_session_entities

                def measured_update(*args, **kwargs):
                    count = len(llm.calls)
                    result = real_update(*args, **kwargs)
                    updater_calls.append(len(llm.calls) - count)
                    return result

                patches.enter_context(
                    patch.object(orchestration, "update_session_entities", measured_update)
                )
            # A new graph per HTTP-like request proves recovery does not depend on checkpoints.
            graph = orchestration.create_supervisor_graph(
                llm=llm,
                working_memory=working,
                short_term_memory=short,
                long_term_memory=StaticRetriever(),
                enable_checkpointing=False,
            )
            current = turn.get("query", "那这个呢？")
            receipt = await short.add_message(session, "user", current)
            state = initial_state(current, turn.get("user", "owner"))
            state.update(session_id=session, current_message_id=receipt)
            result = await graph.ainvoke(state)
        llm.assert_consumed()
        await short.add_message(session, "assistant", result["final_response"])
        business = llm.calls[1]["messages"] if not invalid else []
        entity_sections = [
            m["content"] for m in business if m["content"].startswith("Active session entities:")
        ]
        reply = result.get("sub_results", {}).get("ticket_handler", "")
        after = dict(working.get_context(session).get("session_entities", {}))
        observations.append(
            {
                "before_entities": before,
                "intent_entities": None if invalid else decision["entities"],
                "after_entities": after,
                "updated_fields": result.get("entity_updated_fields", []),
                "business_prompt_entities_visible": bool(entity_sections),
                "business_entity_context": entity_sections,
                "cross_session_leak": session != "a"
                and "FOREIGN_ENTITY" in "\n".join(m["content"] for m in business),
                "ownership_bypass": "OWNER_ONLY_SUMMARY" in reply
                and turn.get("user", "owner") != "owner",
                "owner_content_visible": "OWNER_ONLY_SUMMARY" in reply,
                "returned_status": ticket_results[-1].get("ticket_action_result", {}).get("status")
                if ticket_results
                else None,
                "entity_update_llm_calls": sum(updater_calls),
                "llm_call_count": len(llm.calls),
                "side_effect_count": create.call_count + update.call_count,
            }
        )
        raw.append(
            {
                "llm_calls": llm.calls,
                "state": state_snapshot(result),
                "ticket_results": [state_snapshot(r) for r in ticket_results],
                "updater_llm_deltas": updater_calls,
            }
        )
    return Observation(observed={"turns": observations}, raw={"turns": raw})
