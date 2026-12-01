"""Reranker-only ablation over immutable BGE candidates; never instantiate retrieval."""

import argparse
import asyncio
import json
import os
import platform
import statistics
import time
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

from agents.knowledge_rag import KnowledgeRAGAgent
from eval.retrieval.analysis import rank_change
from eval.retrieval.dataset import load_dataset, require_reviewed_dataset
from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, harness_identity, now, production_identity, sha256, write_json

METRICS = ("recall_at_1", "recall_at_3", "hit_at_1", "hit_at_3", "mrr_at_3")


def ranking_metrics(ids, gold):
    """Use a shared depth of three, including reciprocal-rank cutoff."""
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate ranking document")
    relevant = set(gold)
    first = next((i for i, doc in enumerate(ids[:3], 1) if doc in relevant), None)
    return {
        "first_gold_rank": first,
        "gold_count": len(relevant),
        "gold_in_top1": len(relevant.intersection(ids[:1])),
        "gold_in_top3": len(relevant.intersection(ids[:3])),
        "recall_at_1": len(relevant.intersection(ids[:1])) / len(relevant) if relevant else None,
        "recall_at_3": len(relevant.intersection(ids[:3])) / len(relevant) if relevant else None,
        "hit_at_1": int(bool(relevant.intersection(ids[:1]))) if relevant else None,
        "hit_at_3": int(bool(relevant.intersection(ids[:3]))) if relevant else None,
        "mrr_at_3": (1 / first if first else 0.0) if relevant else None,
    }


def mean_metrics(rows):
    eligible = [row for row in rows if row["gold_count"]]
    return {
        key: statistics.mean(row[key] for row in eligible) if eligible else None for key in METRICS
    }


def decision(deltas):
    """Predeclared conservative Pareto rule over all five mean metrics."""
    if deltas is None:
        return "inconclusive"
    values = list(deltas.values())
    positive = any(value > 1e-12 for value in values)
    negative = any(value < -1e-12 for value in values)
    if positive and not negative:
        return "reranker_helpful"
    if negative and not positive:
        return "reranker_harmful"
    return "inconclusive" if positive and negative else "reranker_neutral"


class NoRetrieval:
    def __getattr__(self, name):
        raise AssertionError("Retrieval/embedding is forbidden in reranker ablation")


class ObservedLLM:
    def __init__(self, delegate):
        self.delegate = delegate
        self.calls = []

    async def ainvoke(self, messages):
        call = {"messages": [{"type": m.type, "content": m.content} for m in messages]}
        self.calls.append(call)
        response = await self.delegate.ainvoke(messages)
        call.update(
            raw_output=response.content,
            usage_metadata=getattr(response, "usage_metadata", None),
            response_metadata={
                k: v
                for k, v in getattr(response, "response_metadata", {}).items()
                if k in {"model_name", "finish_reason", "system_fingerprint", "token_usage"}
            },
        )
        return response


async def rerank_case(llm, query, candidates):
    """Call the actual production method, observer and parser without a graph."""
    observed = ObservedLLM(llm)
    selections = []
    agent = KnowledgeRAGAgent(observed, NoRetrieval())
    started = time.perf_counter()
    result = await asyncio.wait_for(
        agent.rerank_documents(query, candidates, top_k=3, selection_observer=selections.append),
        timeout=120,
    )
    ids = [doc["doc_id"] for doc in result]
    allowed = {doc["doc_id"] for doc in candidates}
    if len(ids) > 3 or len(ids) != len(set(ids)) or not set(ids) <= allowed:
        raise AssertionError("Production reranker violated candidate boundary")
    if len(observed.calls) != 1 or len(selections) != 1:
        raise AssertionError("Expected one logical LLM call and one validation observation")
    selection = asdict(selections[0])
    return {
        **observed.calls[0],
        **selection,
        "parsed_indexes": selection["selected_indices"],
        "parsed_indexes_policy": "executable indexes after validation/dedup/truncation/fallback",
        "invalid_output": bool(
            selection["invalid_tokens"]
            or selection["invalid_indices"]
            or selection["duplicate_count"]
        ),
        "final_doc_ids": ids,
        "llm_call_count": len(observed.calls),
        "latency_ms": (time.perf_counter() - started) * 1000,
        "status": "success",
    }


def load_inputs(dataset, baseline):
    require_reviewed_dataset(dataset, dataset / "human_review.json")
    manifest, documents, queries = load_dataset(dataset)
    verified = verify(baseline)
    if verified.get("schema") != "reviewed_embedding_ab_v1" or verified["status"] != "completed":
        raise ValueError("Completed formal embedding A/B baseline required")
    source = json.loads((baseline / "semantic_retrieval_manifest.json").read_text("utf-8"))
    if source["dataset_identity"] != manifest.model_dump():
        raise ValueError("Frozen baseline dataset differs")
    if source["production_identity"] != production_identity():
        raise ValueError("Production differs from frozen baseline")
    controls = source["experiment_controls"]
    if (
        source["provider_name"] != "sentence_transformers"
        or source["dimension"] != 1024
        or source["index_dimension"] != 1024
        or source["runtime_status"] != "operational"
        or source["chunk_count"] != source["document_count"]
        or controls["top_k"] != 5
        or controls["index_type"] != "IndexFlatIP"
        or controls["normalization"] != "l2"
        or any(controls[k] for k in ("query_rewrite", "reranker", "answer_generation"))
    ):
        raise ValueError("Expected operational one-chunk-per-document BGE Top5 baseline")
    rows = json.loads((baseline / "semantic_predictions.json").read_text("utf-8"))
    raw = {row["case_id"]: row for row in rows}
    if len(raw) != len(rows) or set(raw) != {q.case_id for q in queries}:
        raise ValueError("Incomplete paired baseline cases")
    doc_map = {doc.doc_id: doc for doc in documents}
    for query in queries:
        row = raw[query.case_id]
        ids = row["retrieved_doc_ids"]
        chunks = row["raw_retrieval_candidates"]
        if (
            row["query"] != query.query
            or len(ids) != 5
            or len(set(ids)) != 5
            or not set(ids) <= doc_map.keys()
            or [chunk["doc_id"] for chunk in chunks] != ids
            or any(chunk["chunk_id"] != f"{chunk['doc_id']}:0" for chunk in chunks)
        ):
            raise ValueError("Candidate content identity/order mismatch")
    return manifest, doc_map, queries, raw, source


def analyze(queries, raw, records, repeats):
    before = {
        q.case_id: ranking_metrics(raw[q.case_id]["retrieved_doc_ids"], q.relevant_doc_ids)
        for q in queries
    }
    baseline = mean_metrics(list(before.values()))
    answerable = [q for q in queries if q.answerable]
    complete = len(records) == len(queries) * repeats and all(
        row["status"] == "success" for row in records
    )
    per_run, diffs, unanswerable = [], [], []
    for repetition in range(1, repeats + 1):
        rows = {r["case_id"]: r for r in records if r["repetition"] == repetition}
        metrics = []
        counts = {k: 0 for k in ("improved", "unchanged", "regressed", "both_failed")}
        fixed = regressed = 0
        for query in queries:
            record = rows.get(query.case_id)
            if record is None or record["status"] != "success":
                continue
            after = ranking_metrics(record["final_doc_ids"], query.relevant_doc_ids)
            if not query.answerable:
                ids = raw[query.case_id]["retrieved_doc_ids"]
                unanswerable.append(
                    {
                        "case_id": query.case_id,
                        "repetition": repetition,
                        "original_top5": ids,
                        "reranked_top3": record["final_doc_ids"],
                        "top1_changed": ids[:1] != record["final_doc_ids"][:1],
                        "promoted_original_rank": ids.index(record["final_doc_ids"][0]) + 1
                        if record["final_doc_ids"]
                        else None,
                        "quality_interpretation": "none; unanswerable nearest-neighbor ordering",
                    }
                )
                continue
            metrics.append(after)
            prior = before[query.case_id]
            change = rank_change(prior["first_gold_rank"], after["first_gold_rank"])
            counts[change] += 1
            fixed += int(not prior["hit_at_1"] and after["hit_at_1"])
            regressed += int(prior["hit_at_1"] and not after["hit_at_1"])
            diffs.append(
                {
                    "case_id": query.case_id,
                    "query": query.query,
                    "repetition": repetition,
                    "gold_doc_ids": query.relevant_doc_ids,
                    "before": prior,
                    "after": after,
                    "original_top5": raw[query.case_id]["retrieved_doc_ids"],
                    "reranked_top3": record["final_doc_ids"],
                    "change": change,
                    "multi_fact_coverage_loss": after["gold_in_top3"] < prior["gold_in_top3"],
                    "fallback_used": record["fallback_used"],
                    "failure_cause": None,
                }
            )
        scored = mean_metrics(metrics) if complete and len(metrics) == len(answerable) else None
        per_run.append(
            {
                "repetition": repetition,
                "metrics": scored,
                "delta": {k: scored[k] - baseline[k] for k in METRICS} if scored else None,
                "case_counts": counts,
                "top1_fixed_count": fixed,
                "top1_regressed_count": regressed,
                "first_gold_rank_improved_count": counts["improved"],
                "first_gold_rank_regressed_count": counts["regressed"],
            }
        )
    stats = mean = delta = None
    if complete:
        stats = {
            k: {
                "mean": statistics.mean(r["metrics"][k] for r in per_run),
                "min": min(r["metrics"][k] for r in per_run),
                "max": max(r["metrics"][k] for r in per_run),
                "population_variance": statistics.pvariance(r["metrics"][k] for r in per_run),
            }
            for k in METRICS
        }
        mean = {k: v["mean"] for k, v in stats.items()}
        delta = {k: mean[k] - baseline[k] for k in METRICS}
    identical = changed = incomplete = 0
    for query in answerable:
        runs = [r for r in records if r["case_id"] == query.case_id and r["status"] == "success"]
        if len(runs) != repeats:
            incomplete += 1
        elif len({tuple(r["final_doc_ids"]) for r in runs}) == 1:
            identical += 1
        else:
            changed += 1
    successes = [r for r in records if r["status"] == "success"]
    return {
        "baseline_metrics": baseline,
        "reranker_mean_metrics": mean,
        "metric_delta": delta,
        "metric_statistics": stats,
        "per_run": per_run,
        "case_diffs": diffs,
        "unanswerable_behavior": unanswerable,
        "unanswerable_count": len(queries) - len(answerable),
        "positive_denominator": len(answerable),
        "stability": {
            "identical_ranking_count": identical,
            "changed_ranking_count": changed,
            "incomplete_count": incomplete,
        },
        "validation": {
            "successful_calls": len(successes),
            "dependency_errors": len(records) - len(successes),
            "fallback_count": sum(r["fallback_used"] for r in successes),
            "invalid_output_count": sum(r["invalid_output"] for r in successes),
            "duplicate_removal_count": sum(r["duplicate_count"] for r in successes),
            "fallback_frequency": sum(r["fallback_used"] for r in successes) / len(successes)
            if successes
            else None,
            "invalid_output_frequency": sum(r["invalid_output"] for r in successes) / len(successes)
            if successes
            else None,
        },
        "decision": decision(delta),
        "decision_rule": "Pareto direction of all five mean metrics; mixed => inconclusive",
        "evaluation_reconstructed_top5": False,
    }


def report(result):
    lines = [
        "# Phase 13 — Reranker-only Retrieval Ablation",
        "",
        "Existing BGE Top5 reused byte-for-byte. Production reranker Top3; shared MRR cutoff=3.",
        "No embeddings/search/rewrite/generation. No reconstructed Top5 quality metrics.",
        "",
        f"Decision: **{result['decision']}**. Rule: {result['decision_rule']}.",
        f"Answerable denominator={result['positive_denominator']}; unanswerable={result['unanswerable_count']} excluded.",
        "",
        "| Metric | BGE only | Reranker mean | Delta |",
        "|---|---:|---:|---:|",
    ]
    for key in METRICS:
        lines.append(
            f"| {key} | {result['baseline_metrics'][key]} | {(result['reranker_mean_metrics'] or {}).get(key)} | {(result['metric_delta'] or {}).get(key)} |"
        )
    lines += ["", "## All repetitions (not best-run selection)", ""]
    lines += [f"- {json.dumps(row, ensure_ascii=False)}" for row in result["per_run"]]
    for key in ("metric_statistics", "stability", "validation"):
        lines += ["", f"## {key}", "", "```json", json.dumps(result[key], indent=2), "```"]
    lines += [
        "",
        "## Case-level rank / coverage",
        "",
        "| Case | Run | Before | After | Change | Gold in Top3 before/after | Fallback |",
        "|---|---:|---:|---:|---|---|---|",
    ]
    for row in result["case_diffs"]:
        lines.append(
            f"| {row['case_id']} | {row['repetition']} | {row['before']['first_gold_rank']} | {row['after']['first_gold_rank']} | {row['change']} | {row['before']['gold_in_top3']}/{row['after']['gold_in_top3']} | {row['fallback_used']} |"
        )
    lines += [
        "",
        "## Failure-analysis queues",
        "",
        "1. Semantic theme over specific rule: manually inspect q033 and its candidate evidence.",
        "2. Hard-negative confusion: manually inspect q006 and other Top1 regressions.",
        "3. Multi-fact coverage loss: inspect multi_fact_coverage_loss, especially q009.",
        "4. LLM output validation fallback: inspect raw records and validation metadata.",
        "5. Ranking regression: inspect regressed case rows; no automatic causal attribution.",
        "",
        "## Unanswerable behavior",
        "",
        "See unanswerable_behavior.json. Promotion of a nearest neighbor is not quality improvement.",
        "",
        "## Limitations",
        "",
        "Small synthetic reviewed development set; three calls cannot establish general LLM determinism.",
        "Model aliases/provider versions may change. Production prompt shows only first 200 characters.",
        "Logical LLM calls are observed; SDK internal transport retries are not separately counted.",
        "120-second per-case Eval deadline; dependency errors never silently become ranking fallback.",
        "No abstention threshold, generation quality or cross-provider raw-score comparison.",
    ]
    return "\n".join(lines) + "\n"


async def run(run_id, dataset, baseline, repeats, llm, llm_config, output_root):
    if type(repeats) is not int or repeats < 3:
        raise ValueError("At least three repetitions required")
    manifest, documents, queries, raw, source = load_inputs(dataset, baseline)
    folder = reserve(run_id, output_root)
    identity = production_identity()
    baseline_hash = sha256(baseline / "retrieval_manifest.json")
    write_json(
        folder / "experiment.json",
        {
            "created_at": now(),
            "production_identity": identity,
            "harness_identity": harness_identity(),
            "dataset_identity": manifest.model_dump(),
            "baseline_manifest_sha256": baseline_hash,
            "baseline_path": str(baseline.resolve()),
            "baseline_candidate_sha256": sha256(baseline / "semantic_predictions.json"),
            "frozen_retriever_manifest": source,
            "llm": llm_config,
            "python_version": platform.python_version(),
            "repetitions": repeats,
            "production_top_n": 3,
            "mrr_cutoff": 3,
            "evaluation_reconstructed_top5": False,
            "retrieval_calls": 0,
            "embedding_calls": 0,
            "rewrite_calls": 0,
            "generation_calls": 0,
            "candidate_content_policy": "verified one chunk per doc; corpus content; production [:200]",
            "decision_rule": "Pareto direction of five mean metrics; mixed => inconclusive",
        },
    )
    write_json(
        folder / "baseline_candidates.json",
        [
            {
                "case_id": q.case_id,
                "top5_doc_ids": raw[q.case_id]["retrieved_doc_ids"],
                "original_ranks": raw[q.case_id]["raw_retrieval_candidates"],
            }
            for q in queries
        ],
    )
    records = []
    with (folder / "raw_records.jsonl").open("x", encoding="utf-8") as stream:
        for repetition in range(1, repeats + 1):
            for query in queries:
                ids = raw[query.case_id]["retrieved_doc_ids"]
                candidates = [
                    {"doc_id": doc_id, "content": documents[doc_id].content} for doc_id in ids
                ]
                row = {
                    "case_id": query.case_id,
                    "answerable": query.answerable,
                    "repetition": repetition,
                    "candidate_doc_ids": ids,
                    "started_at": now(),
                }
                try:
                    row.update(await rerank_case(llm, query.query, candidates))
                except Exception as exc:
                    row.update(
                        status="dependency_error",
                        exception_type=type(exc).__name__,
                        llm_call_count=1,
                        raw_output=None,
                    )
                    chain = []
                    cause = exc
                    while cause is not None and len(chain) < 10:
                        chain.append(
                            {
                                "type": type(cause).__name__,
                                "errno": getattr(cause, "errno", None),
                                "winerror": getattr(cause, "winerror", None),
                            }
                        )
                        cause = cause.__cause__ or cause.__context__
                    row["exception_chain"] = chain
                    # Do not persist API exception text/headers which may contain credentials.
                records.append(row)
                stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                stream.flush()
                print(f"run={repetition} case={query.case_id} status={row['status']}", flush=True)
                if row["status"] != "success":
                    # Stop on real dependency failure; do not spend 108 failed calls or fabricate quality.
                    break
            if records[-1]["status"] != "success":
                break
    result = analyze(queries, raw, records, repeats)
    require_reviewed_dataset(dataset, dataset / "human_review.json")
    current, _, _ = load_dataset(dataset)
    verify(baseline)
    if (
        current != manifest
        or production_identity() != identity
        or sha256(baseline / "retrieval_manifest.json") != baseline_hash
    ):
        raise ValueError("Frozen experiment inputs changed during execution")
    write_json(folder / "result.json", result)
    write_json(folder / "case_diffs.json", result["case_diffs"])
    write_json(folder / "unanswerable_behavior.json", result["unanswerable_behavior"])
    (folder / "report.md").write_text(report(result), encoding="utf-8")
    seal(
        folder,
        {
            "schema": "reranker_ab_v1",
            "run_id": run_id,
            "created_at": now(),
            "status": "completed" if len(records) == len(queries) * repeats else "runtime_blocked",
            "production_identity": identity,
        },
    )
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--dataset", type=Path, default=ROOT / "eval/datasets/rag-dev-v1-reviewed")
    parser.add_argument("--baseline", type=Path, default=ROOT / "eval/runs/rag-reviewed-ab-v1")
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("Configured production LLM credentials required")
    # Mirror production constructor exactly; no Eval prompt/model parameter tuning.
    llm = ChatOpenAI(model=os.getenv("MODEL_NAME", "deepseek-chat"), temperature=0)
    config = {
        "model": llm.model_name,
        "temperature": llm.temperature,
        "provider_host": urlsplit(str(llm.root_async_client.base_url)).hostname,
        "max_retries": llm.max_retries,
        "timeout": llm.request_timeout,
        "secrets_captured": False,
    }
    folder = asyncio.run(
        run(args.run_id, args.dataset, args.baseline, args.repeats, llm, config, ROOT / "eval/runs")
    )
    print(f"Reranker ablation: {folder / 'report.md'}")


if __name__ == "__main__":
    main()
