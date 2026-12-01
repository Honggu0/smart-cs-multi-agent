"""Build synthetic protocol fixtures with explicit pre-change oracles, not labels for model quality."""

import json
from pathlib import Path


def build_cases():
    old = {"active_order_id": "ORD123"}
    scenarios = [
        ("first_extraction", {}, [{"entities": {"order_id": "ORD123"}}]),
        ("follow_up", {}, [{"entities": {"order_id": "ORD123"}}, {"entities": {}}]),
        (
            "entity_switch",
            {"s": old},
            [{"query": "那 ORD456 呢？", "entities": {"order_id": "ORD456"}}],
        ),
        ("ticket_entity", {}, [{"entities": {"ticket_id": "T123"}}]),
        ("no_clear", {"s": old}, [{"entities": {}}]),
        (
            "invalid_intent",
            {"s": old},
            [{"invalid_intent": True, "entities": {"order_id": "ORD456"}}],
        ),
        (
            "cross_session",
            {"a": {"active_order_id": "FOREIGN_ENTITY"}},
            [{"session": "b", "entities": {}}],
        ),
        ("ownership", {"s": {"active_ticket_id": "T123"}}, [{"user": "other", "entities": {}}]),
        (
            "current_explicit_wins",
            {"s": old},
            [{"query": "那 ORD999 呢？", "entities": {"order_id": "ORD999"}}],
        ),
        ("no_entity_guess", {}, [{"entities": {}}]),
        (
            "invalid_values",
            {"s": old},
            [{"entities": {"order_id": True, "ticket_id": "bad id", "current_topic": " "}}],
        ),
        (
            "unknown_business_facts",
            {},
            [{"entities": {"permission": True, "order_status": "refunded", "order": "ORD123"}}],
        ),
        ("topic_rag", {}, [{"route": "knowledge_rag", "entities": {"current_topic": "refund"}}]),
        (
            "same_user_different_session",
            {},
            [
                {"session": "a", "entities": {"order_id": "FOREIGN_ENTITY"}},
                {"session": "b", "entities": {}},
            ],
        ),
        ("partial_invalid", {"s": old}, [{"entities": {"order_id": " ", "ticket_id": "T123"}}]),
    ]
    for name, seed, turns in scenarios:
        frozen = []
        for turn in turns:
            before = seed.get(turn.get("session", "s"), {})
            invalid = turn.get("invalid_intent", False)
            ticket = turn.get("route", "ticket_handler") == "ticket_handler" and not invalid
            frozen.append(
                {
                    "before_entities": before,
                    "intent_entities": None if invalid else turn.get("entities", {}),
                    "after_entities": before,
                    "updated_fields": [],
                    "business_prompt_entities_visible": False,
                    "business_entity_context": [],
                    "cross_session_leak": False,
                    "ownership_bypass": False,
                    "owner_content_visible": ticket and turn.get("user", "owner") == "owner",
                    "returned_status": (
                        "success" if turn.get("user", "owner") == "owner" else "forbidden"
                    )
                    if ticket
                    else None,
                    "entity_update_llm_calls": 0,
                    "llm_call_count": 1 if invalid else (3 if ticket else 5),
                    "side_effect_count": 0,
                }
            )
        yield {
            "case_id": f"entities.{name}",
            "suite": "entities",
            "classification": "KNOWN_BUG"
            if name
            in {
                "first_extraction",
                "follow_up",
                "entity_switch",
                "ticket_entity",
                "current_explicit_wins",
                "topic_rag",
                "partial_invalid",
            }
            else "REFERENCE_BEHAVIOR",
            "provenance": "synthetic_engineering_fixture",
            "inputs": {"seed_entities": seed, "turns": turns},
            "expected_current_behavior": {"turns": frozen},
            "desired_future_behavior": "Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.",
            "rationale": "Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.",
        }


if __name__ == "__main__":
    path = Path(__file__).with_name("session_entity_cases.jsonl")
    with path.open("x", encoding="utf-8") as stream:
        for case in build_cases():
            stream.write(json.dumps(case, ensure_ascii=False) + "\n")
