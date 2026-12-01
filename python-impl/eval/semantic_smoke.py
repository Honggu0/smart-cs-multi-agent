"""Opt-in local semantic retrieval plumbing smoke; never computes quality scores."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from eval.run import ROOT, write_json
from eval.safety import offline_execution
from memory.embeddings import SentenceTransformersEmbeddingProvider
from memory.long_term import LongTermMemory


def run_smoke(model_name):
    fixture = json.loads((ROOT / "eval/fixtures/semantic_smoke.json").read_text("utf-8"))
    provider = SentenceTransformersEmbeddingProvider(model_name)
    with TemporaryDirectory() as folder:
        memory = LongTermMemory(str(Path(folder) / "index"), embedding_provider=provider)
        if memory._index is None:
            raise RuntimeError("Semantic FAISS smoke requires FAISS")
        memory.add_documents_batch(fixture["documents"])
        results = [
            {"query": query, "results": memory.search(query)} for query in fixture["queries"]
        ]
        memory.save()
        return {
            "status": "completed",
            "provider_name": provider.provider_name,
            "model_name": provider.model_name,
            "dimension": provider.dimension,
            "normalized": True,
            "document_batch_count": 1,
            "query_embed_count": len(results),
            "results": results,
            "model_quality_metrics": None,
            "provenance": fixture["provenance"],
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True, help="Already provisioned local model")
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    with offline_execution():
        result = run_smoke(args.model)
    write_json(args.output, result)


if __name__ == "__main__":
    main()
