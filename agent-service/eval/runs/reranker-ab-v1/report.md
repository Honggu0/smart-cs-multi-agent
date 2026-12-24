# Phase 13 — Reranker-only Retrieval Ablation

Existing BGE Top5 reused byte-for-byte. Production reranker Top3; shared MRR cutoff=3.
No embeddings/search/rewrite/generation. No reconstructed Top5 quality metrics.

Decision: **inconclusive**. Rule: Pareto direction of all five mean metrics; mixed => inconclusive.
Answerable denominator=28; unanswerable=8 excluded.

| Metric | BGE only | Reranker mean | Delta |
|---|---:|---:|---:|
| recall_at_1 | 0.9107142857142857 | None | None |
| recall_at_3 | 1.0 | None | None |
| hit_at_1 | 0.9285714285714286 | None | None |
| hit_at_3 | 1 | None | None |
| mrr_at_3 | 0.9642857142857143 | None | None |

## All repetitions (not best-run selection)

- {"repetition": 1, "metrics": null, "delta": null, "case_counts": {"improved": 0, "unchanged": 0, "regressed": 0, "both_failed": 0}, "top1_fixed_count": 0, "top1_regressed_count": 0, "first_gold_rank_improved_count": 0, "first_gold_rank_regressed_count": 0}
- {"repetition": 2, "metrics": null, "delta": null, "case_counts": {"improved": 0, "unchanged": 0, "regressed": 0, "both_failed": 0}, "top1_fixed_count": 0, "top1_regressed_count": 0, "first_gold_rank_improved_count": 0, "first_gold_rank_regressed_count": 0}
- {"repetition": 3, "metrics": null, "delta": null, "case_counts": {"improved": 0, "unchanged": 0, "regressed": 0, "both_failed": 0}, "top1_fixed_count": 0, "top1_regressed_count": 0, "first_gold_rank_improved_count": 0, "first_gold_rank_regressed_count": 0}

## metric_statistics

```json
null
```

## stability

```json
{
  "identical_ranking_count": 0,
  "changed_ranking_count": 0,
  "incomplete_count": 28
}
```

## validation

```json
{
  "successful_calls": 0,
  "dependency_errors": 1,
  "fallback_count": 0,
  "invalid_output_count": 0,
  "duplicate_removal_count": 0,
  "fallback_frequency": null,
  "invalid_output_frequency": null
}
```

## Case-level rank / coverage

| Case | Run | Before | After | Change | Gold in Top3 before/after | Fallback |
|---|---:|---:|---:|---|---|---|

## Failure-analysis queues

1. Semantic theme over specific rule: manually inspect q033 and its candidate evidence.
2. Hard-negative confusion: manually inspect q006 and other Top1 regressions.
3. Multi-fact coverage loss: inspect multi_fact_coverage_loss, especially q009.
4. LLM output validation fallback: inspect raw records and validation metadata.
5. Ranking regression: inspect regressed case rows; no automatic causal attribution.

## Unanswerable behavior

See unanswerable_behavior.json. Promotion of a nearest neighbor is not quality improvement.

## Limitations

Small synthetic reviewed development set; three calls cannot establish general LLM determinism.
Model aliases/provider versions may change. Production prompt shows only first 200 characters.
Logical LLM calls are observed; SDK internal transport retries are not separately counted.
120-second per-case Eval deadline; dependency errors never silently become ranking fallback.
No abstention threshold, generation quality or cross-provider raw-score comparison.
