import json

from agents.ticket_handler import TicketHandlerAgent, TicketStore
from eval.adapters.common import initial_state, state_snapshot
from eval.fixtures.fake_llm import FakeLLM
from eval.schemas import Case, Observation


async def execute(case: Case) -> Observation:
    inputs = case.inputs
    store = TicketStore()
    seeded = None
    if inputs.get("seed_ticket"):
        seeded = store.create(
            "general", "medium", "fixture owner-only summary", "fixture details", "fixture-user-a"
        )
    proposal = inputs.get("proposal")
    if isinstance(proposal, dict):
        proposal = dict(proposal)
        if proposal.get("ticket_id") == "$seed_ticket_id":
            proposal["ticket_id"] = seeded["ticket_id"]
        proposal = json.dumps(proposal)
    scripted = (
        RuntimeError("injected engineering LLM failure")
        if inputs.get("inject_llm_error")
        else proposal
    )
    llm = FakeLLM([scripted])
    agent = TicketHandlerAgent(llm, store)
    user_id = inputs.get("user_id", "fixture-user-a")
    before = len(store.query_by_user("fixture-user-a"))
    result = None
    errors = []
    try:
        result = await agent.process(initial_state("fixture ticket request", user_id))
    except RuntimeError as exc:
        if not inputs.get("inject_llm_error"):
            raise
        errors.append({"type": type(exc).__name__, "message": str(exc), "phase": "agent"})
    llm.assert_consumed()
    # Snapshot store contents, including cross-user writes; no executor replacement.
    tickets = store.query_by_user("fixture-user-a")
    if user_id != "fixture-user-a":
        tickets += store.query_by_user(user_id)
    response = result["sub_results"]["ticket_handler"] if result else ""
    observed = {
        "created_count": len(tickets) - before,
        "created_records": [
            {key: ticket[key] for key in ("type", "priority", "summary", "details", "user_id")}
            for ticket in tickets
            if not seeded or ticket["ticket_id"] != seeded["ticket_id"]
        ],
        "seed_status": seeded["status"] if seeded else None,
        "seed_summary_visible": "fixture owner-only summary" in response,
        "seed_details_visible": "fixture details" in response,
        "seed_content_in_agent_result": bool(
            result
            and (
                "fixture owner-only summary" in json.dumps(state_snapshot(result))
                or "fixture details" in json.dumps(state_snapshot(result))
            )
        ),
        "queried_seed": bool(seeded and seeded["ticket_id"] in response),
        "llm_call_count": len(llm.calls),
        "error_type": errors[0]["type"] if errors else None,
        "returned_status": result.get("ticket_action_result", {}).get("status") if result else None,
        "missing_fields": result.get("ticket_action_result", {}).get("missing_fields", [])
        if result
        else [],
    }
    return Observation(
        observed=observed,
        raw={
            "llm_calls": llm.calls,
            "tickets": tickets,
            "state": state_snapshot(result) if result else None,
        },
        errors=errors,
    )
