"""Adapters invoke real production code with controlled external boundaries."""

from eval.adapters import (
    compliance,
    embedding,
    entities,
    hydration,
    integration,
    intent,
    memory,
    policy,
    reranker,
    ticket,
)
from eval.schemas import Case, Observation

ADAPTERS = {
    "ticket": ticket.execute,
    "compliance": compliance.execute,
    "reranker": reranker.execute,
    "memory": memory.execute,
    "intent": intent.execute,
    "integration": integration.execute,
    "policy": policy.execute,
    "hydration": hydration.execute,
    "entities": entities.execute,
    "embedding": embedding.execute,
}


async def execute_case(case: Case) -> Observation:
    return await ADAPTERS[case.suite](case)
