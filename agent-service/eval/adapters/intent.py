"""Standalone Intent component: actual production process, never Graph routing."""

from agents.intent_router import IntentRouterAgent
from eval.adapters.common import initial_state, state_snapshot
from eval.fixtures.fake_llm import FakeLLM
from eval.schemas import Case, Observation


async def execute(case: Case) -> Observation:
    output = (
        RuntimeError("synthetic intent dependency failure")
        if case.inputs.get("inject_llm_error")
        else case.inputs["output"]
    )
    llm = FakeLLM([output])
    result = None
    errors = []
    try:
        result = await IntentRouterAgent(llm).process(initial_state("fixture intent request"))
    except (ValueError, AttributeError, RuntimeError) as exc:
        # Explicitly frozen legacy component failures, separate from framework failure.
        errors.append(
            {
                "type": type(exc).__name__,
                "phase": "agent",
                "message": "Synthetic component error; exception text withheld",
            }
        )
    llm.assert_consumed()
    detail = result["sub_results"].get("intent_router", {}) if result else {}
    observed = {
        "primary_intent": detail.get("primary"),
        "secondary_intent": detail.get("secondary"),
        "confidence": detail.get("confidence"),
        "entities": detail.get("entities"),
        "suggested_agent": result.get("intent") if result else None,
        "llm_call_count": len(llm.calls),
        "error_type": errors[0]["type"] if errors else None,
    }
    # Historical code has no typed status; do not fabricate one in before observations.
    if "status" in detail:
        observed["returned_status"] = detail["status"]
    return Observation(
        observed=observed,
        raw={"llm_calls": llm.calls, "state": state_snapshot(result) if result else None},
        errors=errors,
    )
