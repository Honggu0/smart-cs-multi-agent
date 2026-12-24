"""Real offline app startup + authenticated HTTP routes, without business LLM calls."""

import argparse
import asyncio
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import httpx

from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, environment_snapshot, now, production_identity, write_json
from eval.safety import offline_execution


async def run(run_id: str, model: Path):
    if not model.is_dir():
        raise ValueError("An existing local SentenceTransformers model directory is required")
    folder = reserve(run_id, ROOT / "eval/runs")
    identity = production_identity()
    result = {"status": "runtime_blocked", "business_llm_calls": 0, "model_quality_metrics": None}
    with (
        TemporaryDirectory() as temporary,
        patch.dict(
            os.environ,
            {
                "HF_HUB_OFFLINE": "1",
                "TRANSFORMERS_OFFLINE": "1",
                "HF_HUB_DISABLE_PROGRESS_BARS": "1",
                "EMBEDDING_PROVIDER": "sentence_transformers",
                "EMBEDDING_MODEL": str(model.resolve()),
                "FAISS_INDEX_PATH": str(Path(temporary) / "isolated.index"),
                "TICKET_DB_PATH": str(Path(temporary) / "tickets.sqlite3"),
                "OTEL_EXPORTER_OTLP_ENDPOINT": "",
                "LANGCHAIN_TRACING_V2": "false",
                "LANGSMITH_TRACING": "false",
            },
        ),
    ):
        try:
            with offline_execution():
                from api import main as api
                from memory.embeddings import DeterministicTestEmbeddingProvider

                # Tokens are only read for the local HTTP request; never persisted in evidence.
                credentials = json.loads((ROOT / ".local/demo-credentials.json").read_text("utf-8"))
                user_id, token = next(iter(credentials.items()))
                with (
                    patch.object(
                        DeterministicTestEmbeddingProvider,
                        "embed_documents",
                        side_effect=AssertionError("Test provider forbidden"),
                    ) as test_documents,
                    patch.object(
                        DeterministicTestEmbeddingProvider,
                        "embed_query",
                        side_effect=AssertionError("Test provider forbidden"),
                    ) as test_query,
                ):
                    async with api.lifespan(api.app):
                        provider = api.long_term_memory.embedding_provider
                        hits = api.long_term_memory.search("退款多久到账？", top_k=3)
                        async with httpx.AsyncClient(
                            transport=httpx.ASGITransport(app=api.app), base_url="http://test"
                        ) as client:
                            health = await client.get("/health")
                            denied = await client.get("/api/me")
                            me = await client.get(
                                "/api/me", headers={"Authorization": f"Bearer {token}"}
                            )
                            tools = await client.get(
                                "/api/tools", headers={"Authorization": f"Bearer {token}"}
                            )
                            page = await client.get("/")
                        if (
                            health.status_code != 200
                            or denied.status_code != 401
                            or me.status_code != 200
                            or me.json() != {"user_id": user_id}
                            or tools.status_code != 200
                            or page.status_code != 200
                            or provider.provider_name != "sentence_transformers"
                            or provider.dimension != 1024
                            or api.long_term_memory._index.d != 1024
                            or not hits
                        ):
                            raise AssertionError(
                                "Local application startup/auth/semantic invariant failed"
                            )
                        result.update(
                            {
                                "status": "operational",
                                "provider_name": provider.provider_name,
                                "model_path": provider.model_name,
                                "device": "cpu",
                                "dimension": provider.dimension,
                                "index_dimension": api.long_term_memory._index.d,
                                "indexed_demo_document_count": api.long_term_memory._index.ntotal,
                                "retrieved_ids": [hit["id"] for hit in hits],
                                "route_statuses": {
                                    "health": health.status_code,
                                    "unauthenticated_me": denied.status_code,
                                    "authenticated_me": me.status_code,
                                    "tools": tools.status_code,
                                    "frontend": page.status_code,
                                },
                                "deterministic_provider_calls": test_documents.call_count
                                + test_query.call_count,
                                "outbound_network_policy": "blocked during startup and HTTP probes",
                                "credential_values_captured": False,
                            }
                        )
        except Exception as exc:
            # No dependency/config/HTTP payload text can leak credentials into the artifact.
            result["exception_type"] = type(exc).__name__
    if production_identity() != identity:
        raise RuntimeError("Source changed during local app smoke")
    write_json(folder / "result.json", result)
    environment = environment_snapshot()
    environment.update(
        {
            "dotenv_loaded": True,
            "model_provider": "configured production LLM initialized but not invoked",
            "network_policy": "blocked during real app startup and HTTP probes",
        }
    )
    write_json(folder / "environment.json", environment)
    seal(
        folder,
        {
            "schema": "local_app_smoke_v1",
            "status": result["status"],
            "production_identity": identity,
            "created_at": now(),
            "model_quality_metrics": None,
        },
    )
    verify(folder)
    print(
        json.dumps(
            {
                "run_id": run_id,
                "status": result["status"],
                "exception_type": result.get("exception_type"),
            }
        )
    )
    return result["status"] == "operational"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--model", type=Path, required=True)
    args = parser.parse_args()
    return 0 if asyncio.run(run(args.run_id, args.model)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
