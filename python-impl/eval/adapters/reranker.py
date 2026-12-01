from dataclasses import asdict

from agents.knowledge_rag import KnowledgeRAGAgent
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.memory_backends import StaticRetriever
from eval.schemas import Case, Observation


async def execute(case: Case) -> Observation:
    inputs = case.inputs
    llm = FakeLLM([inputs["output"]])
    documents = [
        {"id": name, "source": "synthetic.txt", "content": f"fixture {name}"}
        for name in inputs["doc_ids"]
    ]
    selections = []
    result = await KnowledgeRAGAgent(llm, StaticRetriever()).rerank_documents(
        "fixture query", documents, top_k=inputs["top_n"], selection_observer=selections.append
    )
    llm.assert_consumed()
    return Observation(
        observed={
            "doc_ids": [doc["id"] for doc in result],
            "returned_count": len(result),
            "fallback_used": selections[0].fallback_used,
            "selected_indices": list(selections[0].selected_indices),
            "invalid_indices": list(selections[0].invalid_indices),
            "duplicate_count": selections[0].duplicate_count,
            "candidate_count": selections[0].candidate_count,
            "selected_count": selections[0].selected_count,
            "llm_call_count": len(llm.calls),
        },
        raw={
            "llm_calls": llm.calls,
            "candidate_documents": documents,
            "result": result,
            "selection": asdict(selections[0]),
        },
    )
