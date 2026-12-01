"""Frozen retrieval-only runs: python -m eval.retrieval.run. No LLM path."""

import argparse
import json
import math
import re
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

from eval.metrics.retrieval import case_metrics, summarize
from eval.retrieval.dataset import GoldReviewRequired, load_dataset, require_reviewed_dataset
from eval.run import (
    ROOT,
    environment_snapshot,
    harness_identity,
    now,
    production_identity,
    sha256,
    write_json,
)
from eval.safety import offline_execution
from memory.embeddings import (
    DeterministicTestEmbeddingProvider,
    SentenceTransformersEmbeddingProvider,
)
from memory.long_term import LongTermMemory


def reserve(run_id, output_root):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", run_id):
        raise ValueError("Invalid run id")
    folder = output_root / run_id
    folder.mkdir(parents=True, exist_ok=False)
    return folder


def seal(folder, manifest):
    manifest["artifact_sha256"] = {
        p.name: sha256(p) for p in sorted(folder.iterdir()) if p.is_file()
    }
    write_json(folder / "retrieval_manifest.json", manifest)


def verify(folder):
    manifest = json.loads((folder / "retrieval_manifest.json").read_text("utf-8"))
    hashes = manifest["artifact_sha256"]
    if set(p.name for p in folder.iterdir()) != set(hashes) | {"retrieval_manifest.json"}:
        raise ValueError("Artifact inventory mismatch")
    for name, value in hashes.items():
        if Path(name).name != name or name in {".", ".."} or sha256(folder / name) != value:
            raise ValueError("Artifact hash mismatch")
    return manifest


def require_operational_runtime(folder, provider):
    if folder is None:
        raise ValueError("Operational real semantic runtime evidence required before scored A/B")
    manifest = verify(folder)
    result = json.loads((folder / "result.json").read_text("utf-8"))
    if (
        manifest.get("schema") != "runtime_smoke_v1"
        or manifest.get("status") != "completed"
        or result.get("status") != "completed"
        or result.get("real_semantic_provider_executed") is not True
        or result.get("provider_name") != "sentence_transformers"
    ):
        raise ValueError("Runtime evidence does not prove operational real semantic pipeline")
    if manifest.get("production_identity") != production_identity():
        raise ValueError("Runtime evidence uses different production code")
    dimension = result.get("dimension")
    if (
        type(dimension) is not int
        or dimension <= 0
        or dimension != result.get("index_dimension")
        or result.get("document_count", 0) <= 0
        or result.get("query_count", 0) <= 0
    ):
        raise ValueError("Runtime smoke vector/index/count evidence invalid")
    if (
        not result.get("document_vector_norms")
        or not result.get("query_vector_norms")
        or not result.get("retrieved_doc_ids")
    ):
        raise ValueError("Smoke requires actual document/query norms and retrieved IDs")
    if (
        len(result["document_vector_norms"]) != result["document_count"]
        or len(result["query_vector_norms"]) != result["query_count"]
        or len(result["retrieved_doc_ids"]) != result["query_count"]
        or not all(
            isinstance(ids, list)
            and ids
            and all(isinstance(doc_id, str) and doc_id for doc_id in ids)
            for ids in result["retrieved_doc_ids"]
        )
    ):
        raise ValueError("Smoke norm/retrieval inventories differ from execution counts")
    norms = result["document_vector_norms"] + result["query_vector_norms"]
    if any(
        type(value) not in (float, int) or not math.isfinite(value) or abs(value - 1) > 1e-5
        for value in norms
    ):
        raise ValueError("Smoke norms must be finite and normalized")
    if provider.provider_name == "sentence_transformers" and (
        provider.model_name != result.get("model_name") or provider.dimension != dimension
    ):
        raise ValueError("Semantic model differs from operational smoke")
    return result


def _run_retrieval(
    run_id,
    dataset,
    provider,
    *,
    score=False,
    review=None,
    runtime_evidence=None,
    output_root=ROOT / "eval/runs",
):
    manifest, documents, queries = load_dataset(dataset)
    raw_status = (
        "raw_completed" if manifest.review_status == "fully_reviewed" else "pending_human_review"
    )
    approval = require_reviewed_dataset(dataset, review) if score else None
    runtime = require_operational_runtime(runtime_evidence, provider) if score else None
    folder = reserve(run_id, output_root)
    identity = production_identity()
    records, timings, counts = [], [], {"document_batch_count": 0, "query_embed_count": 0}
    query_norms = []

    # Proxy records actual calls without changing the provider or semantic vectors.
    class ObservedProvider:
        dimension = provider.dimension
        provider_name = provider.provider_name
        model_name = provider.model_name

        def embed_documents(self, texts):
            counts["document_batch_count"] += 1
            return provider.embed_documents(texts)

        def embed_query(self, text):
            counts["query_embed_count"] += 1
            vector = provider.embed_query(text)
            if vector.shape != (provider.dimension,) or not np.isfinite(vector).all():
                raise ValueError("Query embedding shape or finiteness invalid")
            norm = float(np.linalg.norm(vector))
            if not math.isfinite(norm) or abs(norm - 1) > 1e-5:
                raise ValueError("Query embedding must be nonzero and normalized")
            query_norms.append(norm)
            return vector

    with offline_execution(), TemporaryDirectory() as temporary:
        memory = LongTermMemory(
            str(Path(temporary) / "index"), embedding_provider=ObservedProvider()
        )
        if memory._index is None:
            raise RuntimeError("FAISS is required; keyword fallback is not a retrieval benchmark")
        chunks = [
            {
                "content": chunk,
                "source": doc.source,
                "metadata": {"benchmark_doc_id": doc.doc_id, "chunk_id": f"{doc.doc_id}:{index}"},
            }
            for doc in documents
            for index, chunk in enumerate(LongTermMemory._chunk_text(doc.content, 512, 128))
        ]
        started = time.perf_counter()
        memory.add_documents_batch(chunks)
        build_ms = (time.perf_counter() - started) * 1000
        vectors = memory._index.reconstruct_n(0, len(chunks))
        norms = np.linalg.norm(vectors, axis=1)
        for query in queries:
            duration = {"query_embed_ms": 0.0, "search_ms": 0.0}
            original_embed = memory.embedding_provider.embed_query
            original_search = memory._index.search

            def timed_embed(text):
                started = time.perf_counter()
                result = original_embed(text)
                duration["query_embed_ms"] += (time.perf_counter() - started) * 1000
                return result

            def timed_search(*args, **kwargs):
                started = time.perf_counter()
                result = original_search(*args, **kwargs)
                duration["search_ms"] += (time.perf_counter() - started) * 1000
                return result

            with (
                patch.object(memory.embedding_provider, "embed_query", timed_embed),
                patch.object(memory._index, "search", timed_search),
            ):
                candidates = memory.search(query.query, top_k=5)
            raw = [
                {
                    "rank": rank,
                    "doc_id": candidate["metadata"]["benchmark_doc_id"],
                    "chunk_id": candidate["metadata"]["chunk_id"],
                    "score": candidate["score"],
                }
                for rank, candidate in enumerate(candidates, 1)
            ]
            if any(not math.isfinite(row["score"]) for row in raw):
                raise ValueError("Nonfinite retrieval score")
            ids = list(dict.fromkeys(row["doc_id"] for row in raw))
            metrics = case_metrics(ids, query.relevant_doc_ids) if score else None
            records.append(
                {
                    "case_id": query.case_id,
                    "query": query.query,
                    "provider_name": provider.provider_name,
                    "model_name": provider.model_name,
                    "query_embedding_dimension": provider.dimension,
                    "query_vector_norm": query_norms[-1],
                    "index_dimension": memory._index.d,
                    "runtime_status": "operational",
                    "category": query.category,
                    "difficulty": query.difficulty,
                    "query_type": query.query_type,
                    "answerable": query.answerable,
                    "gold_doc_ids": query.relevant_doc_ids if score else None,
                    "candidate_relevant_doc_ids": query.relevant_doc_ids if not score else None,
                    "retrieved_doc_ids": ids,
                    "raw_retrieval_candidates": raw,
                    "scores": [row["score"] for row in raw],
                    **(metrics or {}),
                    "error_category": (
                        "unreviewed_gold"
                        if manifest.review_status != "fully_reviewed"
                        else "not_scored"
                    )
                    if not score
                    else (
                        "not_applicable_unanswerable"
                        if not query.answerable
                        else ("needs_human_diagnosis" if not metrics["hit_at_5"] else None)
                    ),
                    "chunking_limitation": len(chunks) > len(documents),
                    "automatic_failure_cause": None,
                }
            )
            timings.append({"case_id": query.case_id, **duration})
        index_dimension = memory._index.d
    if production_identity() != identity:
        raise ValueError("Production code changed during run")
    for name in ("manifest.json", "corpus.jsonl", "queries.jsonl"):
        (folder / ("dataset_manifest.json" if name == "manifest.json" else name)).write_bytes(
            (dataset / name).read_bytes()
        )
    if approval:
        write_json(folder / "human_review.json", approval.model_dump())
    write_json(folder / "predictions.json", records)
    write_json(
        folder / "scores.json",
        {"model_quality_metrics": summarize(records), **summarize(records)}
        if score
        else {"status": raw_status, "metrics": None, "model_quality_metrics": None},
    )
    write_json(
        folder / "timings.json",
        {
            "label": "single_run_development_timing_not_percentiles",
            "index_build_ms": build_ms,
            "queries": timings,
        },
    )
    write_json(folder / "errors.json", [])
    write_json(
        folder / "environment.json",
        {**environment_snapshot(), "model_provider": provider.provider_name},
    )
    run_manifest = {
        "schema": "rag_retrieval_v1",
        "run_id": run_id,
        "created_at": now(),
        "status": "completed" if score else raw_status,
        "label": "deterministic synthetic baseline"
        if provider.provider_name == "deterministic_test"
        else "real semantic retrieval",
        "provider_name": provider.provider_name,
        "model_name": provider.model_name,
        "dimension": provider.dimension,
        "device": "cpu",
        "index_dimension": index_dimension,
        "vector_norm_range": [float(norms.min()), float(norms.max())],
        "query_vector_norm_range": [min(query_norms), max(query_norms)],
        "document_vector_norms": norms.tolist(),
        "query_vector_norms": query_norms,
        "document_embedding_count": len(chunks),
        "search_completion_count": len(records),
        "runtime_status": "operational",
        "runtime_failure_count": 0,
        "document_count": len(documents),
        "chunk_count": len(chunks),
        "query_count": len(queries),
        **counts,
        "dataset_identity": manifest.model_dump(),
        "effective_gold_reviewed": score,
        "model_quality_metrics": summarize(records) if score else None,
        "runtime_evidence_sha256": sha256(runtime_evidence / "retrieval_manifest.json")
        if runtime
        else None,
        "production_identity": identity,
        "harness_identity": harness_identity(),
        "experiment_controls": {
            "top_k": 5,
            "metric_ks": [1, 3, 5],
            "mrr_cutoff": 5,
            "index_type": "IndexFlatIP",
            "normalization": "l2",
            "chunk_size": 512,
            "chunk_overlap": 128,
            "query_rewrite": False,
            "reranker": False,
            "answer_generation": False,
            "document_rank_policy": "stable_doc_dedup_after_top5_chunks_no_backfill",
        },
    }
    seal(folder, run_manifest)
    return run_manifest


def run_retrieval(
    run_id,
    dataset,
    provider,
    *,
    score=False,
    review=None,
    runtime_evidence=None,
    output_root=ROOT / "eval/runs",
):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", run_id):
        raise ValueError("Invalid run id")
    existed = (output_root / run_id).exists()
    try:
        return _run_retrieval(
            run_id,
            dataset,
            provider,
            score=score,
            review=review,
            runtime_evidence=runtime_evidence,
            output_root=output_root,
        )
    except FileExistsError:
        raise
    except Exception as exc:
        folder = output_root / run_id
        # Preserve partial/new failures, but never touch an already sealed run.
        if not existed and folder.is_dir() and not (folder / "retrieval_manifest.json").exists():
            write_json(
                folder / "failure.json",
                {"error_type": type(exc).__name__, "error_text_withheld": True, "metrics": None},
            )
            if not (folder / "environment.json").exists():
                write_json(
                    folder / "environment.json",
                    {**environment_snapshot(), "model_provider": provider.provider_name},
                )
            seal(
                folder,
                {
                    "schema": "failed_retrieval_v1",
                    "run_id": run_id,
                    "created_at": now(),
                    "status": "failed",
                    "production_identity": production_identity(),
                },
            )
        raise


def compare_runs(run_id, deterministic, semantic, *, output_root=ROOT / "eval/runs"):
    left, right = verify(deterministic), verify(semantic)
    if (
        left["provider_name"] != "deterministic_test"
        or right["provider_name"] != "sentence_transformers"
    ):
        raise ValueError("Comparison requires deterministic vs actual semantic provider")
    if not all(
        row["status"] == "completed" and row["effective_gold_reviewed"] for row in (left, right)
    ):
        raise ValueError("Both scored runs require human-reviewed gold")
    if not all(
        row["dataset_identity"]["review_status"] == "fully_reviewed" for row in (left, right)
    ):
        raise GoldReviewRequired("Comparison requires fully reviewed dataset")
    if not left.get("runtime_evidence_sha256") or left.get("runtime_evidence_sha256") != right.get(
        "runtime_evidence_sha256"
    ):
        raise ValueError("Comparison requires identical operational real runtime evidence")
    for key in ("dataset_identity", "experiment_controls", "production_identity"):
        if left[key] != right[key]:
            raise ValueError(f"Single-variable comparison mismatch: {key}")
    for name in ("corpus.jsonl", "queries.jsonl"):
        key = "corpus_sha256" if name == "corpus.jsonl" else "queries_sha256"
        if (
            sha256(deterministic / name) != sha256(semantic / name)
            or sha256(deterministic / name) != left["dataset_identity"][key]
        ):
            raise ValueError("Corpus/query artifact bytes differ from frozen identity")
    if sha256(deterministic / "human_review.json") != sha256(semantic / "human_review.json"):
        raise ValueError("Gold review differs between experiments")
    scores_left = json.loads((deterministic / "scores.json").read_text("utf-8"))
    scores_right = json.loads((semantic / "scores.json").read_text("utf-8"))
    metrics_left = scores_left["overall"]["metrics"]
    metrics_right = scores_right["overall"]["metrics"]
    rows = {
        key: {
            "deterministic": value,
            "semantic": metrics_right[key],
            "delta": metrics_right[key] - value
            if value is not None and metrics_right[key] is not None
            else None,
        }
        for key, value in metrics_left.items()
    }
    folder = reserve(run_id, output_root)
    write_json(
        folder / "comparison.json",
        {
            "metrics": rows,
            "group_results": {
                "deterministic": scores_left["groups"],
                "semantic": scores_right["groups"],
            },
        },
    )
    report = (
        "# Development retrieval comparison\n\n| Metric | Deterministic | Semantic | Delta |\n|---|---:|---:|---:|\n"
        + "".join(
            f"| {key} | {row['deterministic']} | {row['semantic']} | {row['delta']} |\n"
            for key, row in rows.items()
        )
    )
    (folder / "report.md").write_text(report, encoding="utf-8")
    seal(
        folder,
        {
            "schema": "rag_comparison_v1",
            "run_id": run_id,
            "created_at": now(),
            "inputs": {
                "deterministic_manifest_sha256": sha256(deterministic / "retrieval_manifest.json"),
                "semantic_manifest_sha256": sha256(semantic / "retrieval_manifest.json"),
            },
            "dataset_identity": left["dataset_identity"],
            "experiment_controls": left["experiment_controls"],
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id")
    parser.add_argument("--dataset", type=Path)
    parser.add_argument("--provider", choices=["deterministic_test", "sentence_transformers"])
    parser.add_argument("--model")
    parser.add_argument("--score", action="store_true")
    parser.add_argument("--human-review", type=Path)
    parser.add_argument("--runtime-evidence", type=Path)
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--compare", nargs=2, type=Path)
    args = parser.parse_args()
    if args.verify:
        verify(args.verify)
        print("artifact integrity verified")
        return
    if not args.run_id:
        parser.error("--run-id required")
    if args.compare:
        compare_runs(args.run_id, *args.compare)
        return
    if args.dataset is None or args.provider is None:
        parser.error("--dataset and --provider required")
    with offline_execution():
        provider = (
            DeterministicTestEmbeddingProvider()
            if args.provider == "deterministic_test"
            else SentenceTransformersEmbeddingProvider(args.model or "")
        )
        result = run_retrieval(
            args.run_id,
            args.dataset,
            provider,
            score=args.score,
            review=args.human_review,
            runtime_evidence=args.runtime_evidence,
        )
    print(json.dumps({"run_id": result["run_id"], "status": result["status"]}))


if __name__ == "__main__":
    main()
