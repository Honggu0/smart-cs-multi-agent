"""Real initialization probe and explicit blocked artifacts; no downloads or mock smoke."""

import argparse
import importlib.metadata
import importlib.util
import json
import os
import platform
import time
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from eval.retrieval.run import reserve, seal
from eval.run import ROOT, now, production_identity, write_json
from eval.safety import offline_execution
from memory.embeddings import (
    DeterministicTestEmbeddingProvider,
    SentenceTransformersEmbeddingProvider,
)
from memory.long_term import LongTermMemory


def environment_probe():
    configuration = {}
    path = ROOT / ".env"
    if path.exists():
        for line in path.read_text("utf-8-sig").splitlines():
            key, separator, value = line.partition("=")
            if separator and key.strip() in {"EMBEDDING_PROVIDER", "EMBEDDING_MODEL"}:
                configuration[key.strip()] = value.strip().strip("\"'")
    packages = {
        name: importlib.metadata.version(name) if importlib.util.find_spec(module) else None
        for name, module in [
            ("sentence-transformers", "sentence_transformers"),
            ("torch", "torch"),
            ("faiss-cpu", "faiss"),
        ]
    }
    root = Path(os.getenv("HF_HOME", str(Path.home() / ".cache/huggingface"))) / "hub"
    cache = [
        {
            "model": folder.name,
            "snapshot_count": len(list((folder / "snapshots").glob("*"))),
            "cached_blob_bytes": sum(
                p.stat().st_size for p in (folder / "blobs").glob("*") if p.is_file()
            ),
        }
        for folder in root.glob("models--BAAI--bge-*")
    ]
    cuda = None
    if packages["torch"]:
        import torch

        cuda = torch.cuda.is_available()
    return {
        "python_version": platform.python_version(),
        "packages": packages,
        "cpu_available": True,
        "cuda_runtime_available": cuda,
        "embedding_dotenv_allowlist": configuration,
        "embedding_process_allowlist": {
            key: os.getenv(key) for key in ("EMBEDDING_PROVIDER", "EMBEDDING_MODEL")
        },
        "bge_cache_inventory": cache,
        "secrets_captured": False,
    }


def record_runtime(run_id="semantic-runtime-validation-v1"):
    environment = environment_probe()
    checks = []
    # These are actual semantic constructor attempts, not mocked successes.
    for label, path in [
        (
            "configured_model",
            environment["embedding_process_allowlist"].get("EMBEDDING_MODEL")
            or environment["embedding_dotenv_allowlist"].get("EMBEDDING_MODEL")
            or "",
        ),
        ("nonexistent_model_path", str(ROOT / "__missing_phase12_model__")),
    ]:
        try:
            with offline_execution():
                SentenceTransformersEmbeddingProvider(path)
        except Exception as exc:
            checks.append(
                {
                    "case_id": f"runtime.{label}",
                    "status": "explicit_failure",
                    "exception_type": type(exc).__name__,
                    "exception_message_saved": False,
                    "pseudo_fallback_used": False,
                    "isolation_limit": "Missing SDK may prevent isolating model-path failure",
                }
            )
        else:
            checks.append(
                {
                    "case_id": f"runtime.{label}",
                    "status": "initialized",
                    "pseudo_fallback_used": False,
                }
            )
    with TemporaryDirectory() as folder:
        provider = DeterministicTestEmbeddingProvider(dimension=8)
        for label, action in [
            (
                "dimension_mismatch",
                lambda: LongTermMemory(
                    str(Path(folder) / "dimension"), embedding_provider=provider, embedding_dim=7
                ),
            ),
            ("incompatible_index", None),
        ]:
            try:
                if action is not None:
                    action()
                else:
                    path = str(Path(folder) / "index")
                    memory = LongTermMemory(path, embedding_provider=provider)
                    memory.add_document("engineering fixture")
                    memory.save()
                    LongTermMemory(
                        path, embedding_provider=DeterministicTestEmbeddingProvider(dimension=4)
                    )
            except Exception as exc:
                checks.append(
                    {
                        "case_id": f"engineering.{label}",
                        "status": "explicit_failure",
                        "exception_type": type(exc).__name__,
                        "real_semantic_model_used": False,
                        "pseudo_fallback_used": False,
                    }
                )
    # Initialization is not smoke execution. A provisioned model must run semantic_smoke next.
    blocked = (
        not environment["packages"]["sentence-transformers"] or not environment["packages"]["torch"]
    )
    folder = reserve(run_id, ROOT / "eval/runs")
    write_json(folder / "environment.json", environment)
    write_json(folder / "checks.json", checks)
    write_json(
        folder / "result.json",
        {
            "status": "runtime_blocked" if blocked else "smoke_not_executed",
            "real_semantic_provider_executed": False,
            "provider_name": "sentence_transformers",
            "model_name": None,
            "dimension": None,
            "device": "cpu",
            "document_count": None,
            "batch_count": None,
            "query_count": None,
            "index_dimension": None,
            "vector_norm_range": None,
            "metrics": None,
            "model_quality_metrics": None,
        },
    )
    seal(
        folder,
        {
            "schema": "runtime_probe_v1",
            "run_id": run_id,
            "created_at": now(),
            "status": "runtime_blocked" if blocked else "smoke_not_executed",
            "production_identity": production_identity(),
        },
    )


def blocked_result(run_id, status, reason):
    folder = reserve(run_id, ROOT / "eval/runs")
    write_json(
        folder / "result.json",
        {
            "status": status,
            "reason": reason,
            "metrics": None,
            "model_quality_metrics": None,
            "semantic_provider_executed": False,
        },
    )
    write_json(
        folder / "errors.json", [{"type": "RuntimePrerequisiteUnavailable", "reason": reason}]
    )
    (folder / "report.md").write_text(
        f"# Pending evaluation\n\nStatus: {status}\n\n{reason}\n\nNo metric values or semantic quality claims.\n",
        encoding="utf-8",
    )
    seal(
        folder,
        {
            "schema": "blocked_retrieval_v1",
            "run_id": run_id,
            "created_at": now(),
            "status": status,
            "production_identity": production_identity(),
        },
    )


def real_runtime_smoke(run_id, model_name):
    """Actual local semantic pipeline. Constructor is real; never substitute a provider."""
    folder = reserve(run_id, ROOT / "eval/runs")
    counts = {"batch_count": 0, "query_count": 0}
    query_norms = []
    try:
        with offline_execution(), TemporaryDirectory() as temporary:
            provider = SentenceTransformersEmbeddingProvider(model_name)

            class ObservedProvider:
                provider_name = provider.provider_name
                model_name = provider.model_name
                dimension = provider.dimension

                def embed_documents(self, texts):
                    counts["batch_count"] += 1
                    return provider.embed_documents(texts)

                def embed_query(self, text):
                    counts["query_count"] += 1
                    vector = provider.embed_query(text)
                    query_norms.append(float(np.linalg.norm(vector)))
                    return vector

            fixture = json.loads((ROOT / "eval/fixtures/semantic_smoke.json").read_text("utf-8"))
            memory = LongTermMemory(
                str(Path(temporary) / "index"), embedding_provider=ObservedProvider()
            )
            if memory._index is None:
                raise RuntimeError("FAISS required for runtime smoke")
            started = time.perf_counter()
            memory.add_documents_batch(fixture["documents"])
            results = [
                {"query": query, "results": memory.search(query)} for query in fixture["queries"]
            ]
            norms = np.linalg.norm(
                memory._index.reconstruct_n(0, len(fixture["documents"])), axis=1
            )
            result = {
                "status": "completed",
                "real_semantic_provider_executed": True,
                "provider_name": provider.provider_name,
                "model_name": provider.model_name,
                "dimension": provider.dimension,
                "device": "cpu",
                "document_count": len(fixture["documents"]),
                **counts,
                "index_dimension": memory._index.d,
                "vector_norm_range": [float(norms.min()), float(norms.max())],
                "document_vector_norms": norms.tolist(),
                "query_vector_norms": query_norms,
                "retrieved_doc_ids": [[doc["id"] for doc in row["results"]] for row in results],
                "results": results,
                "development_total_ms": (time.perf_counter() - started) * 1000,
                "metrics": None,
                "model_quality_metrics": None,
            }
        write_json(folder / "result.json", result)
        status = "completed"
    except Exception as exc:
        write_json(
            folder / "result.json",
            {
                "status": "runtime_blocked",
                "real_semantic_provider_executed": False,
                "exception_type": type(exc).__name__,
                "exception_text_withheld": True,
                "provider_name": "sentence_transformers",
                "requested_model_name": model_name,
                "model_name": None,
                "dimension": None,
                "device": "cpu",
                "document_count": None,
                **counts,
                "index_dimension": None,
                "document_vector_norms": None,
                "query_vector_norms": None,
                "retrieved_doc_ids": None,
                "metrics": None,
                "model_quality_metrics": None,
            },
        )
        status = "runtime_blocked"
    write_json(folder / "environment.json", environment_probe())
    seal(
        folder,
        {
            "schema": "runtime_smoke_v1",
            "run_id": run_id,
            "created_at": now(),
            "status": status,
            "production_identity": production_identity(),
        },
    )
    return status


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", default="semantic-runtime-validation-v1")
    parser.add_argument("--model")
    args = parser.parse_args()
    if args.model:
        status = real_runtime_smoke(args.run_id, args.model)
        print(status)
        raise SystemExit(0 if status == "completed" else 1)
    record_runtime(args.run_id)


if __name__ == "__main__":
    main()
