"""Measure calls at real node boundaries, independent of scripted output labels."""

from contextlib import ExitStack, contextmanager
from unittest.mock import patch

from agents.compliance_checker import ComplianceCheckerAgent
from agents.intent_router import IntentRouterAgent
from agents.knowledge_rag import KnowledgeRAGAgent
from agents.supervisor import SupervisorNode
from agents.ticket_handler import TicketHandlerAgent


@contextmanager
def observe_graph_calls(llm):
    counts = dict.fromkeys(
        [
            "intent_router_llm_calls",
            "supervisor_llm_calls",
            "business_llm_calls",
            "compliance_llm_calls",
        ],
        0,
    )

    def measured(original, role):
        async def invoke(self, state):
            start = len(llm.calls)
            try:
                return await original(self, state)
            finally:
                counts[role] += len(llm.calls) - start

        return invoke

    with ExitStack() as stack:
        for cls, method, role in [
            (IntentRouterAgent, "process", "intent_router_llm_calls"),
            (SupervisorNode, "route_decision", "supervisor_llm_calls"),
            (KnowledgeRAGAgent, "process", "business_llm_calls"),
            (TicketHandlerAgent, "process", "business_llm_calls"),
            (ComplianceCheckerAgent, "process", "compliance_llm_calls"),
        ]:
            stack.enter_context(patch.object(cls, method, measured(getattr(cls, method), role)))
        yield counts
