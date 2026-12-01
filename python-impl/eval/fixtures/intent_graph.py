"""Synthetic protocol inputs for new Graph nodes, not model quality labels."""

import json


def intent_output(route="ticket_handler", confidence=0.9):
    return json.dumps(
        {
            "primary_intent": {
                "knowledge_rag": "consultation",
                "ticket_handler": "transaction",
                "compliance_checker": "compliance",
            }[route],
            "secondary_intent": "fixture_business",
            "confidence": confidence,
            "entities": {"order": "fixture-order"},
            "suggested_agent": route,
        }
    )
