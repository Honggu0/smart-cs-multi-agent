"""Prompt-only experiment through a message adapter around the production reranker."""

import argparse
import asyncio
import hashlib
import json
import os
import statistics
from urllib.parse import urlsplit

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI

from eval.retrieval.analysis import rank_change
from eval.retrieval.dataset import require_reviewed_dataset
from eval.retrieval.reranker_ab import METRICS, analyze, load_inputs, ranking_metrics, rerank_case
from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, harness_identity, now, production_identity, sha256, write_json

V1_SYSTEM = "你是一个文档相关性排序专家。"
HUMAN_TEMPLATE = (
    "用户查询: {query}\n\n候选文档:\n{doc_summaries}\n\n"
    "请返回最相关的{top_k}个文档的索引号，用逗号分隔，如: 0,2,4"
)
V2_SYSTEM = V1_SYSTEM + (
    "\n按文档是否直接支持回答用户的具体问题排序。区分背景/场景相关、直接回答证据、辅助上下文和误导性近邻。"
    "优先级：直接回答证据 > 回答多个部分所必需的联合证据 > 有用上下文 > 仅主题相似。"
    "优先选择包含所问具体事实、规则、条件、要求、权限、禁止事项或操作步骤的文档；"
    "不要仅因文档匹配背景、实体或主题就将其排在直接回答所问条件的文档之前。"
    "多部分问题应保留回答各部分所需的文档。只返回候选索引，不输出解释。"
)
VARIANTS = {"prompt_v1": V1_SYSTEM, "prompt_v2_specific_evidence": V2_SYSTEM}


def definitions():
    result = {}
    for name, system in VARIANTS.items():
        text = json.dumps(
            [{"type": "system", "content": system}, {"type": "human", "content": HUMAN_TEMPLATE}],
            ensure_ascii=False,
            separators=(",", ":"),
        )
        result[name] = {
            "full_template_text": text,
            "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "system": system,
            "human_template": HUMAN_TEMPLATE,
            "serialization": "UTF-8 canonical role/content JSON; rendered prompts also saved per call",
        }
    return result


class PromptAdapter:
    """Replace only the system text, after checking exact production message shape."""

    def __init__(self, llm, variant, query, candidates):
        if variant not in VARIANTS:
            raise ValueError("Unknown prompt variant")
        self.llm, self.variant = llm, variant
        self.query, self.candidates = query, candidates
        self.messages = None

    async def ainvoke(self, messages):
        summaries = "\n".join(
            f"[{i}] {doc.get('content', '')[:200]}" for i, doc in enumerate(self.candidates)
        )
        expected = HUMAN_TEMPLATE.format(query=self.query, doc_summaries=summaries, top_k=3)
        if (
            len(messages) != 2
            or messages[0].type != "system"
            or messages[0].content != V1_SYSTEM
            or messages[1].type != "human"
            or messages[1].content != expected
        ):
            raise AssertionError("Production prompt differs from frozen v1 template")
        actual = [SystemMessage(content=VARIANTS[self.variant]), messages[1]]
        self.messages = [{"type": m.type, "content": m.content} for m in actual]
        return await self.llm.ainvoke(actual)


def slice_statistics(queries, rows, repeats):
    eligible = [q for q in queries if q.answerable and q.query_type == "hard_negative"]
    if not eligible:
        return {"positive_denominator": 0, "per_run": [], "mean": None, "population_variance": None}
    values = []
    for repetition in range(1, repeats + 1):
        indexed = {r["case_id"]: r for r in rows if r["repetition"] == repetition}
        if any(
            q.case_id not in indexed or indexed[q.case_id]["status"] != "success" for q in eligible
        ):
            return None
        metrics = [
            ranking_metrics(indexed[q.case_id]["final_doc_ids"], q.relevant_doc_ids)
            for q in eligible
        ]
        values.append(
            {
                k: statistics.mean(r[k] for r in metrics)
                for k in ("recall_at_1", "hit_at_1", "mrr_at_3")
            }
        )
    return {
        "positive_denominator": len(eligible),
        "per_run": values,
        "mean": {k: statistics.mean(row[k] for row in values) for k in values[0]},
        "population_variance": {
            k: statistics.pvariance(row[k] for row in values) for k in values[0]
        },
    }


def compare(queries, raw, records, repeats):
    expected = {(v, i, q.case_id) for v in VARIANTS for i in range(1, repeats + 1) for q in queries}
    keys = [(r["variant"], r["repetition"], r["case_id"]) for r in records]
    complete = (
        len(keys) == len(set(keys))
        and set(keys) == expected
        and all(r["status"] == "success" for r in records)
    )
    arms = {}
    for variant in VARIANTS:
        rows = [r for r in records if r["variant"] == variant]
        analysis = analyze(queries, raw, rows, repeats)
        if not complete:
            analysis.update(reranker_mean_metrics=None, metric_statistics=None, metric_delta=None)
            for item in analysis["per_run"]:
                item.update(metrics=None, delta=None)
        analysis["hard_negative"] = slice_statistics(queries, rows, repeats) if complete else None
        analysis["output_length_changes"] = [
            q.case_id
            for q in queries
            if len(
                {
                    len(r["final_doc_ids"])
                    for r in rows
                    if r["case_id"] == q.case_id and r["status"] == "success"
                }
            )
            > 1
        ]
        unanswerable_ids = [q.case_id for q in queries if not q.answerable]
        consensus = {}
        for case_id in unanswerable_ids:
            tops = [
                tuple(r["final_doc_ids"][:1])
                for r in rows
                if r["case_id"] == case_id and r["status"] == "success"
            ]
            consensus[case_id] = max((tops.count(top) for top in set(tops)), default=0) / repeats
        analysis["unanswerable_top1_consensus"] = consensus
        analysis["response_models"] = sorted(
            {r.get("response_metadata", {}).get("model_name") for r in rows} - {None}
        )
        usage = [r.get("usage_metadata") or {} for r in rows]
        analysis["tokens"] = {
            key: sum(u.get(key, 0) for u in usage)
            for key in ("input_tokens", "output_tokens", "total_tokens")
        }
        analysis["tokens"]["missing_usage_count"] = sum(not u for u in usage)
        arms[variant] = analysis
    pairs, unanswerable, guards = [], [], []
    indexed = {(r["variant"], r["repetition"], r["case_id"]): r for r in records}
    if complete:
        for repetition in range(1, repeats + 1):
            guard = dict(
                repetition=repetition,
                top1_fixed_count=0,
                top1_regressed_count=0,
                first_gold_rank_improved_count=0,
                first_gold_rank_regressed_count=0,
                recall_at_3_loss_count=0,
            )
            for query in queries:
                a, b = [indexed[(v, repetition, query.case_id)] for v in VARIANTS]
                left, right = [
                    ranking_metrics(r["final_doc_ids"], query.relevant_doc_ids) for r in (a, b)
                ]
                row = {
                    "case_id": query.case_id,
                    "repetition": repetition,
                    "prompt_v1_doc_ids": a["final_doc_ids"],
                    "prompt_v2_doc_ids": b["final_doc_ids"],
                }
                if not query.answerable:
                    unanswerable.append(
                        {
                            **row,
                            "top1_changed": a["final_doc_ids"][:1] != b["final_doc_ids"][:1],
                            "quality_interpretation": "not scored; no answerability/abstention inference",
                        }
                    )
                    continue
                change = rank_change(left["first_gold_rank"], right["first_gold_rank"])
                pairs.append(
                    {
                        **row,
                        "gold_doc_ids": query.relevant_doc_ids,
                        "before": left,
                        "after": right,
                        "change": change,
                    }
                )
                guard["top1_fixed_count"] += int(not left["hit_at_1"] and right["hit_at_1"])
                guard["top1_regressed_count"] += int(left["hit_at_1"] and not right["hit_at_1"])
                guard["first_gold_rank_improved_count"] += int(change == "improved")
                guard["first_gold_rank_regressed_count"] += int(change == "regressed")
                guard["recall_at_3_loss_count"] += int(right["recall_at_3"] < left["recall_at_3"])
            guards.append(guard)
    delta = None
    outcome = "inconclusive"
    if complete:
        a, b = [arms[v] for v in VARIANTS]
        delta = {k: b["reranker_mean_metrics"][k] - a["reranker_mean_metrics"][k] for k in METRICS}
        hard_delta = (
            {
                k: b["hard_negative"]["mean"][k] - a["hard_negative"]["mean"][k]
                for k in a["hard_negative"]["mean"]
            }
            if a["hard_negative"]["mean"]
            else {}
        )
        nondecreasing = all(d >= -1e-12 for d in [*delta.values(), *hard_delta.values()])
        regressed = any(
            g["top1_regressed_count"]
            or g["first_gold_rank_regressed_count"]
            or g["recall_at_3_loss_count"]
            for g in guards
        )
        stable = b["stability"]["changed_ranking_count"] <= a["stability"]["changed_ranking_count"]
        validation_ok = (
            b["validation"]["fallback_count"] <= a["validation"]["fallback_count"]
            and b["validation"]["invalid_output_count"] <= a["validation"]["invalid_output_count"]
        )
        if (
            nondecreasing
            and not regressed
            and stable
            and validation_ok
            and any(d > 1e-12 for d in delta.values())
        ):
            outcome = "prompt_v2_better"
        elif (
            all(abs(d) <= 1e-12 for d in delta.values())
            and not regressed
            and stable
            and validation_ok
            and all(abs(d) <= 1e-12 for d in hard_delta.values())
        ):
            outcome = "prompt_v2_neutral"
        elif all(d <= 1e-12 for d in [*delta.values(), *hard_delta.values()]) and any(
            d < -1e-12 for d in delta.values()
        ):
            outcome = "prompt_v2_worse"
    concentration_risks = [
        case_id
        for case_id, value in arms["prompt_v2_specific_evidence"][
            "unanswerable_top1_consensus"
        ].items()
        if complete and value > arms["prompt_v1"]["unanswerable_top1_consensus"][case_id]
    ]
    response_models = [arms[v]["response_models"] for v in VARIANTS]
    model_consistent = response_models[0] == response_models[1] and len(response_models[0]) <= 1
    if not model_consistent:
        outcome = "inconclusive"
    return {
        "complete": complete,
        "arms": arms,
        "metric_delta": delta,
        "regression_guards": guards,
        "case_diffs": pairs,
        "unanswerable_pairs": unanswerable,
        "decision": outcome,
        "unanswerable_increased_top1_concentration_cases": concentration_risks,
        "response_model_identity_consistent": model_consistent,
        "decision_rule": "Overall and hard-negative nondecrease; no paired rank/coverage regression; no increased ranking instability or validation failures. Mixed evidence => inconclusive. Unanswerable nearest-neighbor changes are risk observations, not quality metrics.",
    }


def report(result):
    lines = [
        "# Phase 14 — Reranker Prompt Ablation",
        "",
        f"Decision: **{result['decision']}**",
        "",
        "Same frozen BGE Top5; same production parser/fallback/Top3; only system prompt changes.",
        "",
        "| Metric | prompt_v1 mean | prompt_v2 mean | Delta |",
        "|---|---:|---:|---:|",
    ]
    for k in METRICS:
        means = [(result["arms"][v]["reranker_mean_metrics"] or {}).get(k) for v in VARIANTS]
        lines.append(f"| {k} | {means[0]} | {means[1]} | {(result['metric_delta'] or {}).get(k)} |")
    for variant, arm in result["arms"].items():
        for field in (
            "per_run",
            "metric_statistics",
            "hard_negative",
            "stability",
            "output_length_changes",
            "validation",
            "tokens",
        ):
            lines += [
                "",
                f"## {variant} / {field}",
                "",
                "```json",
                json.dumps(arm[field], ensure_ascii=False, indent=2),
                "```",
            ]
    lines += [
        "",
        "## Paired regression guards",
        "",
        "```json",
        json.dumps(result["regression_guards"], indent=2),
        "```",
        "",
        "## Case-level paired diff",
        "",
        "| Case | Run | V1 rank | V2 rank | Change | Gold Top3 V1/V2 |",
        "|---|---:|---:|---:|---|---|",
    ]
    for r in result["case_diffs"]:
        lines.append(
            f"| {r['case_id']} | {r['repetition']} | {r['before']['first_gold_rank']} | {r['after']['first_gold_rank']} | {r['change']} | {r['before']['gold_in_top3']}/{r['after']['gold_in_top3']} |"
        )
    lines += [
        "",
        "## Unanswerable / limitations",
        "",
        "See unanswerable_pairs.json and each arm's unanswerable_behavior.",
        "No abstention threshold; ranking promotion is not answerability or measured confidence.",
        "Small development set, three repetitions, model alias and server cache limitations; no held-out generalization or generation accuracy claim.",
        "Logical API calls recorded; SDK internal transport retry count and monetary pricing not measured.",
        "Prompt templates and SHA256 in prompts.json; actual rendered messages saved in raw_records.jsonl.",
    ]
    return "\n".join(lines) + "\n"


async def run(run_id, dataset, baseline, llm, config, repeats=3, output_root=ROOT / "eval/runs"):
    if type(repeats) is not int or repeats < 3:
        raise ValueError("At least three repetitions per prompt required")
    manifest, docs, queries, raw, source = load_inputs(dataset, baseline)
    prior = ROOT / "eval/runs/reranker-ab-v2"
    verify(prior)
    prior_experiment = json.loads((prior / "experiment.json").read_text("utf-8"))
    if config != prior_experiment["llm"]:
        raise ValueError("LLM configuration differs from Phase 13; prompt-only experiment refused")
    folder = reserve(run_id, output_root)
    identity = production_identity()
    baseline_hash = sha256(baseline / "retrieval_manifest.json")
    write_json(folder / "prompts.json", definitions())
    write_json(
        folder / "experiment.json",
        {
            "created_at": now(),
            "production_identity": identity,
            "harness_identity": harness_identity(),
            "dataset_identity": manifest.model_dump(),
            "frozen_retriever_manifest": source,
            "baseline_manifest_sha256": baseline_hash,
            "phase13_manifest_sha256": sha256(prior / "retrieval_manifest.json"),
            "llm": config,
            "repeats_per_arm": repeats,
            "only_variable": "system_prompt_text",
            "parser_validation_fallback": "unchanged production rerank_documents",
            "retrieval_calls": 0,
            "embedding_calls": 0,
            "rewrite_calls": 0,
            "generation_calls": 0,
            "schedule": "paired per query; arm order reversed on even repetition",
            "decision_rule": "No paired ranking/coverage regression; overall/hard-negative nondecrease; stability/validation nonworsening. No statistical significance claim.",
        },
    )
    write_json(
        folder / "baseline_candidates.json",
        [
            {"case_id": q.case_id, "top5_doc_ids": raw[q.case_id]["retrieved_doc_ids"]}
            for q in queries
        ],
    )
    records = []
    stopped = False
    with (folder / "raw_records.jsonl").open("x", encoding="utf-8") as stream:
        for repetition in range(1, repeats + 1):
            order = list(VARIANTS) if repetition % 2 else list(reversed(VARIANTS))
            for query in queries:
                ids = raw[query.case_id]["retrieved_doc_ids"]
                candidates = [{"doc_id": i, "content": docs[i].content} for i in ids]
                for variant in order:
                    adapter = PromptAdapter(llm, variant, query.query, candidates)
                    row = {
                        "case_id": query.case_id,
                        "answerable": query.answerable,
                        "variant": variant,
                        "repetition": repetition,
                        "candidate_doc_ids": ids,
                        "started_at": now(),
                    }
                    try:
                        row.update(await rerank_case(adapter, query.query, candidates))
                        row["production_original_messages"] = row["messages"]
                        row["messages"] = adapter.messages
                        text = json.dumps(
                            adapter.messages, ensure_ascii=False, separators=(",", ":")
                        )
                        row["rendered_prompt_sha256"] = hashlib.sha256(
                            text.encode("utf-8")
                        ).hexdigest()
                    except Exception as exc:
                        row.update(
                            status="dependency_error",
                            exception_type=type(exc).__name__,
                            llm_call_count=1,
                            messages=adapter.messages,
                        )
                        stopped = True
                    records.append(row)
                    stream.write(json.dumps(row, ensure_ascii=False) + "\n")
                    stream.flush()
                    print(
                        f"run={repetition} variant={variant} case={query.case_id} status={row['status']}",
                        flush=True,
                    )
                    if stopped:
                        break
                if stopped:
                    break
            if stopped:
                break
    result = compare(queries, raw, records, repeats)
    require_reviewed_dataset(dataset, dataset / "human_review.json")
    current, _, _, _, _ = load_inputs(dataset, baseline)
    verify(baseline)
    if (
        current != manifest
        or production_identity() != identity
        or sha256(baseline / "retrieval_manifest.json") != baseline_hash
    ):
        raise ValueError("Frozen inputs changed during experiment")
    write_json(folder / "result.json", result)
    write_json(folder / "case_diffs.json", result["case_diffs"])
    write_json(folder / "unanswerable_pairs.json", result["unanswerable_pairs"])
    (folder / "report.md").write_text(report(result), encoding="utf-8")
    seal(
        folder,
        {
            "schema": "reranker_prompt_ab_v1",
            "run_id": run_id,
            "created_at": now(),
            "status": "completed" if result["complete"] else "runtime_blocked",
            "production_identity": identity,
        },
    )
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    load_dotenv(ROOT / ".env")
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("Production LLM credentials required")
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
        run(
            args.run_id,
            ROOT / "eval/datasets/rag-dev-v1-reviewed",
            ROOT / "eval/runs/rag-reviewed-ab-v1",
            llm,
            config,
        )
    )
    print(f"Prompt ablation report: {folder / 'report.md'}")


if __name__ == "__main__":
    main()
