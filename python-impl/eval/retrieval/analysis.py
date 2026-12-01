"""Post-gate Gold rank analysis; raw scores from different spaces are not comparable."""

from collections import Counter

from eval.metrics.retrieval import case_metrics, summarize


def rank_change(before, after):
    if before is None and after is None:
        return "both_failed"
    if before == after:
        return "unchanged"
    if before is None or (after is not None and after < before):
        return "improved"
    return "regressed"


def formal_analysis(queries, deterministic, semantic):
    if any(query.review_status != "reviewed" for query in queries):
        raise ValueError("Analysis requires reviewed query contracts")
    ids = [query.case_id for query in queries]
    providers = []
    for rows in (deterministic, semantic):
        indexed = {row["case_id"]: row for row in rows}
        if len(indexed) != len(rows) or set(indexed) != set(ids):
            raise ValueError("Complete unique paired predictions required")
        providers.append(indexed)
    scored = [[], []]
    diffs, unanswerable = [], []
    for query in queries:
        pair = [provider[query.case_id] for provider in providers]
        if any(row["query"] != query.query for row in pair):
            raise ValueError("Prediction query differs from reviewed query")
        for target, raw in zip(scored, pair):
            target.append(
                {
                    **raw,
                    "answerable": query.answerable,
                    "category": query.category,
                    "difficulty": query.difficulty,
                    "query_type": query.query_type,
                    "gold_doc_ids": query.relevant_doc_ids,
                    **case_metrics(raw["retrieved_doc_ids"], query.relevant_doc_ids),
                }
            )
        ranks = [rows[-1]["first_relevant_rank"] for rows in scored]
        diffs.append(
            {
                "case_id": query.case_id,
                "query": query.query,
                "answerable": query.answerable,
                "gold_doc_ids": query.relevant_doc_ids,
                "deterministic_retrieved_doc_ids": pair[0]["retrieved_doc_ids"],
                "semantic_retrieved_doc_ids": pair[1]["retrieved_doc_ids"],
                "first_relevant_rank_before": ranks[0],
                "first_relevant_rank_after": ranks[1],
                "change": rank_change(*ranks)
                if query.answerable
                else "not_applicable_unanswerable",
                "automatic_failure_cause": None,
            }
        )
        if not query.answerable:
            unanswerable.append(
                {
                    "case_id": query.case_id,
                    "query": query.query,
                    **{
                        label: {
                            "retrieved_top1": row["retrieved_doc_ids"][:1],
                            "retrieved_top5": row["retrieved_doc_ids"],
                            "similarity_scores": row["scores"],
                            "similarity_distribution": {
                                "count": len(row["scores"]),
                                "min": min(row["scores"]) if row["scores"] else None,
                                "max": max(row["scores"]) if row["scores"] else None,
                                "mean": sum(row["scores"]) / len(row["scores"])
                                if row["scores"]
                                else None,
                            },
                        }
                        for label, row in zip(("deterministic", "semantic"), pair)
                    },
                }
            )
    summaries = [summarize(rows) for rows in scored]
    left, right = [summary["overall"]["metrics"] for summary in summaries]
    return {
        "deterministic": summaries[0],
        "semantic": summaries[1],
        "metric_delta": {
            key: right[key] - value if value is not None and right[key] is not None else None
            for key, value in left.items()
        },
        "case_diffs": diffs,
        "case_change_counts": dict(Counter(row["change"] for row in diffs)),
        "unanswerable_count": len(unanswerable),
        "unanswerable_behavior": unanswerable,
        "limitations": [
            "Different embedding spaces have non-comparable raw scores",
            "Nearest neighbor existence does not imply answerability",
            "No relevance threshold or abstention metric implemented",
            "Failure diagnosis requires human analysis; never attributed automatically to embeddings",
        ],
    }


def formal_report(result):
    lines = [
        "# Reviewed embedding-only development A/B",
        "",
        "Deterministic = deterministic synthetic baseline. Semantic = actual local SentenceTransformers.",
        "Raw similarity scores are not evidence of cross-provider improvement.",
        "",
        "| Metric | Deterministic | Semantic | Delta |",
        "|---|---:|---:|---:|",
    ]
    for key, delta in result["metric_delta"].items():
        label = "MRR@5" if key == "reciprocal_rank" else key
        lines.append(
            f"| {label} | {result['deterministic']['overall']['metrics'][key]} | {result['semantic']['overall']['metrics'][key]} | {delta} |"
        )
    for provider in ("deterministic", "semantic"):
        for field, groups in result[provider]["groups"].items():
            lines += [
                "",
                f"## {provider} / {field}",
                "",
                "| Group | sample_count | Positive denominator | Unanswerable excluded | Metrics |",
                "|---|---:|---:|---:|---|",
            ]
            for group, summary in groups.items():
                lines.append(
                    f"| {group} | {summary['sample_count']} | {summary['answerable_count']} | {summary['unanswerable_excluded_count']} | {summary['metrics']} |"
                )
    lines += [
        "",
        "## Case-level Gold rank diff",
        "",
        "| Case | Before rank | After rank | Change |",
        "|---|---:|---:|---|",
    ]
    for row in result["case_diffs"]:
        lines.append(
            f"| {row['case_id']} | {row['first_relevant_rank_before']} | {row['first_relevant_rank_after']} | {row['change']} |"
        )
    lines += [
        "",
        "## Human failure analysis queue",
        "",
        "Inspect improved, both_failed and regressed cases with corpus evidence. Do not attribute every failure to embedding. Case groups are queues for human analysis, not automatic diagnoses.",
        "",
        f"Unanswerable queries excluded: {result['unanswerable_count']}. See unanswerable_behavior.json for per-provider nearest-neighbor scores. No threshold is applied.",
    ]
    return "\n".join(lines) + "\n"
