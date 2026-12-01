from typing import Any

from langchain_core.messages import HumanMessage

from eval.fixtures.fake_llm import message_snapshot


def initial_state(message: str, user_id: str = "fixture-user-a") -> dict[str, Any]:
    return {
        "messages": [HumanMessage(content=message)],
        "user_id": user_id,
        "session_id": "fixture-session",
        "intent": "",
        "sub_results": {},
        "compliance_passed": True,
        "final_response": "",
        "current_agent": "",
        "retry_count": 0,
        "trace_steps": [],
    }


def state_snapshot(state: dict[str, Any]) -> dict[str, Any]:
    return {**state, "messages": message_snapshot(state.get("messages", []))}
