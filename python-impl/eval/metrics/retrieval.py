"""Binary relevance metrics; unanswerable queries are excluded, never counted as zero."""

from collections import defaultdict


def case_metrics(retrieved_ids, gold_ids, *, ks=(1, 3, 5)):
    if len(retrieved_ids) != len(set(retrieved_ids)):
        raise ValueError("Document-ranked candidates must be deduplicated before scoring")
    gold = set(gold_ids)
    if not gold:
        return {
            "first_relevant_rank": None,
            "reciprocal_rank": None,
            **{f"recall_at_{k}": None for k in ks},
            **{f"hit_at_{k}": None for k in ks},
        }
    first = next((rank for rank, doc_id in enumerate(retrieved_ids[:5], 1) if doc_id in gold), None)
    return {
        "first_relevant_rank": first,
        "reciprocal_rank": 1 / first if first else 0.0,
        **{f"recall_at_{k}": len(set(retrieved_ids[:k]) & gold) / len(gold) for k in ks},
        **{f"hit_at_{k}": bool(set(retrieved_ids[:k]) & gold) for k in ks},
    }


def aggregate(rows):
    eligible = [row for row in rows if row["answerable"]]
    keys = (
        [f"recall_at_{k}" for k in (1, 3, 5)]
        + [f"hit_at_{k}" for k in (1, 3, 5)]
        + ["reciprocal_rank"]
    )
    overall = {
        key: sum(row[key] for row in eligible) / len(eligible) if eligible else None for key in keys
    }
    return {
        "sample_count": len(rows),
        "answerable_count": len(eligible),
        "unanswerable_excluded_count": len(rows) - len(eligible),
        "mrr_cutoff": 5,
        "metrics": overall,
    }


def summarize(rows):
    groups = {}
    for field in ("category", "difficulty", "query_type"):
        buckets = defaultdict(list)
        for row in rows:
            buckets[row[field]].append(row)
        groups[field] = {name: aggregate(values) for name, values in sorted(buckets.items())}
    return {"overall": aggregate(rows), "groups": groups}
