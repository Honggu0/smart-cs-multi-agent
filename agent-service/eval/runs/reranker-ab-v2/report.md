# Phase 13 — Reranker-only Retrieval Ablation

Existing BGE Top5 reused byte-for-byte. Production reranker Top3; shared MRR cutoff=3.
No embeddings/search/rewrite/generation. No reconstructed Top5 quality metrics.

Decision: **reranker_helpful**. Rule: Pareto direction of all five mean metrics; mixed => inconclusive.
Answerable denominator=28; unanswerable=8 excluded.

| Metric | BGE only | Reranker mean | Delta |
|---|---:|---:|---:|
| recall_at_1 | 0.9107142857142857 | 0.9464285714285714 | 0.0357142857142857 |
| recall_at_3 | 1.0 | 1.0 | 0.0 |
| hit_at_1 | 0.9285714285714286 | 0.9642857142857143 | 0.0357142857142857 |
| hit_at_3 | 1 | 1 | 0 |
| mrr_at_3 | 0.9642857142857143 | 0.9821428571428571 | 0.017857142857142794 |

## All repetitions (not best-run selection)

- {"repetition": 1, "metrics": {"recall_at_1": 0.9464285714285714, "recall_at_3": 1.0, "hit_at_1": 0.9642857142857143, "hit_at_3": 1, "mrr_at_3": 0.9821428571428571}, "delta": {"recall_at_1": 0.0357142857142857, "recall_at_3": 0.0, "hit_at_1": 0.0357142857142857, "hit_at_3": 0, "mrr_at_3": 0.017857142857142794}, "case_counts": {"improved": 1, "unchanged": 27, "regressed": 0, "both_failed": 0}, "top1_fixed_count": 1, "top1_regressed_count": 0, "first_gold_rank_improved_count": 1, "first_gold_rank_regressed_count": 0}
- {"repetition": 2, "metrics": {"recall_at_1": 0.9464285714285714, "recall_at_3": 1.0, "hit_at_1": 0.9642857142857143, "hit_at_3": 1, "mrr_at_3": 0.9821428571428571}, "delta": {"recall_at_1": 0.0357142857142857, "recall_at_3": 0.0, "hit_at_1": 0.0357142857142857, "hit_at_3": 0, "mrr_at_3": 0.017857142857142794}, "case_counts": {"improved": 1, "unchanged": 27, "regressed": 0, "both_failed": 0}, "top1_fixed_count": 1, "top1_regressed_count": 0, "first_gold_rank_improved_count": 1, "first_gold_rank_regressed_count": 0}
- {"repetition": 3, "metrics": {"recall_at_1": 0.9464285714285714, "recall_at_3": 1.0, "hit_at_1": 0.9642857142857143, "hit_at_3": 1, "mrr_at_3": 0.9821428571428571}, "delta": {"recall_at_1": 0.0357142857142857, "recall_at_3": 0.0, "hit_at_1": 0.0357142857142857, "hit_at_3": 0, "mrr_at_3": 0.017857142857142794}, "case_counts": {"improved": 1, "unchanged": 27, "regressed": 0, "both_failed": 0}, "top1_fixed_count": 1, "top1_regressed_count": 0, "first_gold_rank_improved_count": 1, "first_gold_rank_regressed_count": 0}

## metric_statistics

```json
{
  "recall_at_1": {
    "mean": 0.9464285714285714,
    "min": 0.9464285714285714,
    "max": 0.9464285714285714,
    "population_variance": 0.0
  },
  "recall_at_3": {
    "mean": 1.0,
    "min": 1.0,
    "max": 1.0,
    "population_variance": 0.0
  },
  "hit_at_1": {
    "mean": 0.9642857142857143,
    "min": 0.9642857142857143,
    "max": 0.9642857142857143,
    "population_variance": 0.0
  },
  "hit_at_3": {
    "mean": 1,
    "min": 1,
    "max": 1,
    "population_variance": 0
  },
  "mrr_at_3": {
    "mean": 0.9821428571428571,
    "min": 0.9821428571428571,
    "max": 0.9821428571428571,
    "population_variance": 0.0
  }
}
```

## stability

```json
{
  "identical_ranking_count": 27,
  "changed_ranking_count": 1,
  "incomplete_count": 0
}
```

## validation

```json
{
  "successful_calls": 108,
  "dependency_errors": 0,
  "fallback_count": 0,
  "invalid_output_count": 0,
  "duplicate_removal_count": 0,
  "fallback_frequency": 0.0,
  "invalid_output_frequency": 0.0
}
```

## Case-level rank / coverage

| Case | Run | Before | After | Change | Gold in Top3 before/after | Fallback |
|---|---:|---:|---:|---|---|---|
| rag-dev.q001 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q002 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q003 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q004 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q006 | 1 | 2 | 1 | improved | 1/1 | False |
| rag-dev.q007 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q008 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q009 | 1 | 1 | 1 | unchanged | 2/2 | False |
| rag-dev.q010 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q011 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q013 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q014 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q015 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q016 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q017 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q018 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q019 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q020 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q022 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q023 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q024 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q027 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q028 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q029 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q030 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q031 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q032 | 1 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q033 | 1 | 2 | 2 | unchanged | 1/1 | False |
| rag-dev.q001 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q002 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q003 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q004 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q006 | 2 | 2 | 1 | improved | 1/1 | False |
| rag-dev.q007 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q008 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q009 | 2 | 1 | 1 | unchanged | 2/2 | False |
| rag-dev.q010 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q011 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q013 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q014 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q015 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q016 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q017 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q018 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q019 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q020 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q022 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q023 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q024 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q027 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q028 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q029 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q030 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q031 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q032 | 2 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q033 | 2 | 2 | 2 | unchanged | 1/1 | False |
| rag-dev.q001 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q002 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q003 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q004 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q006 | 3 | 2 | 1 | improved | 1/1 | False |
| rag-dev.q007 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q008 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q009 | 3 | 1 | 1 | unchanged | 2/2 | False |
| rag-dev.q010 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q011 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q013 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q014 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q015 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q016 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q017 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q018 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q019 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q020 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q022 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q023 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q024 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q027 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q028 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q029 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q030 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q031 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q032 | 3 | 1 | 1 | unchanged | 1/1 | False |
| rag-dev.q033 | 3 | 2 | 2 | unchanged | 1/1 | False |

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
