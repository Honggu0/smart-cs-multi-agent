"""Pre-Gold ranking evidence and human review assistance; never quality scoring."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from eval.retrieval.dataset import load_dataset
from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, now, production_identity, sha256, write_json


def assisted_suggestions(path, query_ids, document_ids):
    text = path.read_text("utf-8")
    sections = re.findall(r"(?ms)^### (rag-dev\.q\d{3})[^\n]*\n(.*?)(?=^### |^## |\Z)", text)
    rows = {}
    for case_id, body in sections:
        if case_id in rows:
            raise ValueError("Duplicate assisted case")

        def field(name):
            match = re.search(rf"(?m)^- {name}：`([^\n]+)`\s*$", body)
            if not match:
                raise ValueError(f"Missing assisted field: {name}")
            return json.loads(match.group(1))

        warning = re.search(r"(?m)^- review_warning：(.*)$", body)
        rows[case_id] = {
            "suggested_answerable": field("suggested_answerable"),
            "suggested_relevant_doc_ids": field("suggested_relevant_doc_ids"),
            "ambiguous": field("ambiguous"),
            "warning": warning.group(1) if warning else "",
        }
        if (
            type(rows[case_id]["suggested_answerable"]) is not bool
            or type(rows[case_id]["ambiguous"]) is not bool
        ):
            raise ValueError("Assisted booleans must be explicit")
        if not set(rows[case_id]["suggested_relevant_doc_ids"]) <= document_ids:
            raise ValueError("Unknown assisted document ID")
    if set(rows) != set(query_ids):
        raise ValueError("Assisted report must cover all queries exactly once")
    return rows


def raw_pair_diff(left, right, suggestions):
    indexed = [{row["case_id"]: row for row in rows} for rows in (left, right)]
    if (
        any(len(mapping) != len(rows) for mapping, rows in zip(indexed, (left, right)))
        or set(indexed[0]) != set(indexed[1])
        or set(indexed[0]) != set(suggestions)
    ):
        raise ValueError("Unique complete paired raw predictions required")
    records = []
    for case_id, before in indexed[0].items():
        after = indexed[1][case_id]
        if before["query"] != after["query"]:
            raise ValueError("Paired queries differ")
        ids = [row["retrieved_doc_ids"] for row in (before, after)]
        suggestion = suggestions[case_id]
        positions = [
            {
                doc: values.index(doc) + 1
                for doc in suggestion["suggested_relevant_doc_ids"]
                if doc in values
            }
            for values in ids
        ]
        best = [min(values.values()) if values else None for values in positions]
        overlap = len(set(ids[0]) & set(ids[1]))
        records.append(
            {
                "case_id": case_id,
                "query": before["query"],
                "assisted_review_suggestion": suggestion,
                "deterministic": {"retrieved_doc_ids": ids[0], "scores": before["scores"]},
                "semantic": {"retrieved_doc_ids": ids[1], "scores": after["scores"]},
                "ranking_changed": ids[0] != ids[1],
                "top1_changed": ids[0][:1] != ids[1][:1],
                "top5_overlap_count": overlap,
                "assisted_candidate_positions": {
                    "deterministic": positions[0],
                    "semantic": positions[1],
                },
                "candidate_annotation": "candidate appears in semantic TopK"
                if positions[1]
                else "no assisted positive candidate listed"
                if not suggestion["suggested_relevant_doc_ids"]
                else "assisted candidate not present in semantic TopK",
                "flags": {
                    "rankings_differ_strongly": overlap <= 2,
                    "semantic_assisted_candidate_much_higher": best[1] is not None
                    and (
                        (best[0] is None and best[1] <= 3)
                        or (best[0] is not None and best[0] - best[1] >= 2)
                    ),
                    "neither_retrieves_assisted_candidates": bool(
                        suggestion["suggested_relevant_doc_ids"]
                    )
                    and not any(positions),
                    "ambiguous_or_likely_unanswerable": suggestion["ambiguous"]
                    or not suggestion["suggested_answerable"],
                },
            }
        )
    return records


def stability(first, second, *, tolerance=1e-6):
    if [row["case_id"] for row in first] != [row["case_id"] for row in second]:
        raise ValueError("Repeat case order differs")
    deltas, ranking_changes = [], []
    for before, after in zip(first, second):
        if before["retrieved_doc_ids"] != after["retrieved_doc_ids"]:
            ranking_changes.append(before["case_id"])
        if len(before["scores"]) != len(after["scores"]):
            raise ValueError("Repeat candidate count differs")
        deltas.extend(abs(a - b) for a, b in zip(before["scores"], after["scores"]))
    return {
        "case_count": len(first),
        "ranking_changes": ranking_changes,
        "rankings_identical": not ranking_changes,
        "scores_exactly_identical": all(delta == 0 for delta in deltas),
        "maximum_absolute_score_difference": max(deltas, default=0),
        "score_tolerance": tolerance,
        "scores_within_tolerance": all(delta <= tolerance for delta in deltas),
        "interpretation": "Observed repeat stability on these CPU runs, not a universal determinism claim",
    }


def review_consistency(dataset, review_path, checklist, assisted):
    _, docs, queries = load_dataset(dataset)
    packet = json.loads(review_path.read_text("utf-8"))
    ids = {query.case_id for query in queries}
    rows = {row["case_id"]: row for row in packet["queries"]}
    if len(rows) != len(packet["queries"]) or set(rows) != ids:
        raise ValueError("Review cases incomplete or duplicate")
    checklist_ids = re.findall(r"(?m)^## (rag-dev\.q\d{3})", checklist.read_text("utf-8"))
    if len(checklist_ids) != len(ids) or set(checklist_ids) != ids:
        raise ValueError("Checklist cases incomplete or duplicate")
    for query in queries:
        if any(
            rows[query.case_id][key] != getattr(query, key)
            for key in (
                "query",
                "answerable",
                "relevant_doc_ids",
                "category",
                "difficulty",
                "query_type",
            )
        ):
            raise ValueError("Review draft differs from candidate query")
    suggestions = assisted_suggestions(assisted, ids, {doc.doc_id for doc in docs})
    if (
        not suggestions["rag-dev.q005"]["warning"]
        or "投诉" not in suggestions["rag-dev.q005"]["warning"]
    ):
        raise ValueError("q005 requires explicit complaint scope warning")
    counts = dict(Counter(row["review_status"] for row in packet["queries"]))
    return {
        "all_case_ids_covered": True,
        "query_count": len(queries),
        "review_status_counts": counts,
        "q005_warning_present": True,
    }, suggestions


def comparison_report(records, documents):
    titles = {doc.doc_id: doc.title for doc in documents}
    lines = [
        "# Human Review Retrieval Comparison",
        "",
        "**Gold 尚未人工确认。这是原始检索证据，不是正式 A/B 或质量评分，不更新人工审核文件。**",
        "",
        "两组 corpus/query/chunking/TopK/FAISS/normalization 相同，仅 embedding provider/model 不同。跨 embedding space 的 raw score 不可直接解释为谁更好。",
        "",
        "标记规则：strong disagreement=Top5 overlap≤2；assisted candidate much higher=候选最佳位置提升至少2位，或从原Top5外进入semantic前三。它们只是排名差异，候选不是Gold。没有建议正例ID时不计算候选出现/缺失标记。",
        "",
    ]
    for row in records:
        suggestion = row["assisted_review_suggestion"]
        lines += [
            f"## {row['case_id']}" + (" — q005重点" if row["case_id"] == "rag-dev.q005" else ""),
            "",
            f"Query：{row['query']}",
            "",
            "Assisted Review Suggestion（不是最终 Gold）：",
            "",
            f"- suggested_answerable：{str(suggestion['suggested_answerable']).lower()}",
            f"- suggested_relevant_doc_ids：{suggestion['suggested_relevant_doc_ids']}",
            f"- warning：{suggestion['warning']}",
            f"- annotation：{row['candidate_annotation']}",
            f"- flags：{row['flags']}",
            f"- Top5 overlap count：{row['top5_overlap_count']}；ranking changed：{row['ranking_changed']}；top1 changed：{row['top1_changed']}",
        ]
        for provider, label in (
            ("deterministic", "Deterministic Top5 — deterministic synthetic baseline"),
            ("semantic", "BGE Top5 — real local BGE"),
        ):
            lines += [
                "",
                f"### {label}",
                "",
                "| Rank | doc_id | title | raw similarity score |",
                "|---:|---|---|---:|",
            ]
            for rank, (doc_id, score) in enumerate(
                zip(row[provider]["retrieved_doc_ids"], row[provider]["scores"]), 1
            ):
                lines.append(f"| {rank} | {doc_id} | {titles[doc_id]} | {score:.9f} |")
        if row["case_id"] == "rag-dev.q005":
            lines += [
                "",
                "**不能由退款计时文档的高语义相似度推断投诉成立、责任、赔偿或受理结果。建议 positive Gold 为空不表示可以自动签署；最终由人工确认。**",
            ]
        lines += [""]
    return "\n".join(lines)


def build_comparison(
    run_id,
    dataset,
    left,
    right,
    *,
    repeat_left,
    repeat_right,
    review_folder,
    output_root=ROOT / "eval/runs",
):
    manifests = [verify(path) for path in (left, right, repeat_left, repeat_right)]
    for key in ("dataset_identity", "experiment_controls", "production_identity"):
        if any(row[key] != manifests[0][key] for row in manifests):
            raise ValueError(f"Raw comparison control mismatch: {key}")
    if [row["provider_name"] for row in manifests] != [
        "deterministic_test",
        "sentence_transformers",
        "deterministic_test",
        "sentence_transformers",
    ]:
        raise ValueError("Expected two real runs per provider")
    for first, second in ((manifests[0], manifests[2]), (manifests[1], manifests[3])):
        if any(first[key] != second[key] for key in ("provider_name", "model_name", "dimension")):
            raise ValueError("Repeat provider identity mismatch")
    raw = [
        json.loads((path / "predictions.json").read_text("utf-8"))
        for path in (left, right, repeat_left, repeat_right)
    ]
    audit, suggestions = review_consistency(
        dataset,
        review_folder / "review.json",
        review_folder / "CHECKLIST.md",
        review_folder / "ASSISTED_REVIEW.md",
    )
    manifest, docs, queries = load_dataset(dataset)
    if manifests[0]["dataset_identity"] != manifest.model_dump() or not all(
        len(rows) == len(queries) for rows in raw
    ):
        raise ValueError("Frozen dataset identity/count mismatch")
    if any(
        row.get("gold_doc_ids") is not None or "hit_at_1" in row for rows in raw for row in rows
    ):
        raise ValueError("Pre-Gold evidence must not contain quality scores")
    records = raw_pair_diff(raw[0], raw[1], suggestions)
    stable = {
        "deterministic": stability(raw[0], raw[2], tolerance=0),
        "semantic": stability(raw[1], raw[3]),
    }
    folder = reserve(run_id, output_root)
    write_json(
        folder / "result.json",
        {
            "status": "raw_evidence_completed",
            "quality_status": "BLOCKED_BY_HUMAN_GOLD",
            "model_quality_metrics": None,
            "case_count": len(records),
            "cases": records,
            "review_consistency_audit": audit,
            "stability": stable,
            "raw_similarity_scores_not_cross_provider_quality": True,
        },
    )
    report = comparison_report(records, docs)
    (folder / "report.md").write_text(report, encoding="utf-8")
    target = review_folder / "RETRIEVAL_COMPARISON.md"
    with target.open("x", encoding="utf-8") as stream:
        stream.write(report)
    seal(
        folder,
        {
            "schema": "pre_gold_ranking_comparison_v1",
            "run_id": run_id,
            "created_at": now(),
            "status": "raw_evidence_completed",
            "production_identity": production_identity(),
            "input_manifest_sha256": {
                path.name: sha256(path / "retrieval_manifest.json")
                for path in (left, right, repeat_left, repeat_right)
            },
            "assisted_report_sha256": sha256(review_folder / "ASSISTED_REVIEW.md"),
            "experiment_controls": manifests[0]["experiment_controls"],
        },
    )
    return stable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--runs", nargs=4, type=Path, required=True)
    parser.add_argument("--review-folder", type=Path, required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            build_comparison(
                args.run_id,
                args.dataset,
                *args.runs[:2],
                repeat_left=args.runs[2],
                repeat_right=args.runs[3],
                review_folder=args.review_folder,
            )
        )
    )


if __name__ == "__main__":
    main()
