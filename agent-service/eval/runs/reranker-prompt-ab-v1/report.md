# Phase 14 — Reranker Prompt Ablation

Decision: **inconclusive**

Same frozen BGE Top5; same production parser/fallback/Top3; only system prompt changes.

| Metric | prompt_v1 mean | prompt_v2 mean | Delta |
|---|---:|---:|---:|
| recall_at_1 | 0.9464285714285714 | 0.9821428571428571 | 0.0357142857142857 |
| recall_at_3 | 1.0 | 1.0 | 0.0 |
| hit_at_1 | 0.9642857142857143 | 1 | 0.0357142857142857 |
| hit_at_3 | 1 | 1 | 0 |
| mrr_at_3 | 0.9821428571428571 | 1.0 | 0.017857142857142905 |

## prompt_v1 / per_run

```json
[
  {
    "repetition": 1,
    "metrics": {
      "recall_at_1": 0.9464285714285714,
      "recall_at_3": 1.0,
      "hit_at_1": 0.9642857142857143,
      "hit_at_3": 1,
      "mrr_at_3": 0.9821428571428571
    },
    "delta": {
      "recall_at_1": 0.0357142857142857,
      "recall_at_3": 0.0,
      "hit_at_1": 0.0357142857142857,
      "hit_at_3": 0,
      "mrr_at_3": 0.017857142857142794
    },
    "case_counts": {
      "improved": 1,
      "unchanged": 27,
      "regressed": 0,
      "both_failed": 0
    },
    "top1_fixed_count": 1,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 1,
    "first_gold_rank_regressed_count": 0
  },
  {
    "repetition": 2,
    "metrics": {
      "recall_at_1": 0.9464285714285714,
      "recall_at_3": 1.0,
      "hit_at_1": 0.9642857142857143,
      "hit_at_3": 1,
      "mrr_at_3": 0.9821428571428571
    },
    "delta": {
      "recall_at_1": 0.0357142857142857,
      "recall_at_3": 0.0,
      "hit_at_1": 0.0357142857142857,
      "hit_at_3": 0,
      "mrr_at_3": 0.017857142857142794
    },
    "case_counts": {
      "improved": 1,
      "unchanged": 27,
      "regressed": 0,
      "both_failed": 0
    },
    "top1_fixed_count": 1,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 1,
    "first_gold_rank_regressed_count": 0
  },
  {
    "repetition": 3,
    "metrics": {
      "recall_at_1": 0.9464285714285714,
      "recall_at_3": 1.0,
      "hit_at_1": 0.9642857142857143,
      "hit_at_3": 1,
      "mrr_at_3": 0.9821428571428571
    },
    "delta": {
      "recall_at_1": 0.0357142857142857,
      "recall_at_3": 0.0,
      "hit_at_1": 0.0357142857142857,
      "hit_at_3": 0,
      "mrr_at_3": 0.017857142857142794
    },
    "case_counts": {
      "improved": 1,
      "unchanged": 27,
      "regressed": 0,
      "both_failed": 0
    },
    "top1_fixed_count": 1,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 1,
    "first_gold_rank_regressed_count": 0
  }
]
```

## prompt_v1 / metric_statistics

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

## prompt_v1 / hard_negative

```json
{
  "positive_denominator": 5,
  "per_run": [
    {
      "recall_at_1": 0.8,
      "hit_at_1": 0.8,
      "mrr_at_3": 0.9
    },
    {
      "recall_at_1": 0.8,
      "hit_at_1": 0.8,
      "mrr_at_3": 0.9
    },
    {
      "recall_at_1": 0.8,
      "hit_at_1": 0.8,
      "mrr_at_3": 0.9
    }
  ],
  "mean": {
    "recall_at_1": 0.8,
    "hit_at_1": 0.8,
    "mrr_at_3": 0.9
  },
  "population_variance": {
    "recall_at_1": 0.0,
    "hit_at_1": 0.0,
    "mrr_at_3": 0.0
  }
}
```

## prompt_v1 / stability

```json
{
  "identical_ranking_count": 27,
  "changed_ranking_count": 1,
  "incomplete_count": 0
}
```

## prompt_v1 / output_length_changes

```json
[
  "rag-dev.q029"
]
```

## prompt_v1 / validation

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

## prompt_v1 / tokens

```json
{
  "input_tokens": 27810,
  "output_tokens": 466,
  "total_tokens": 28276,
  "missing_usage_count": 0
}
```

## prompt_v2_specific_evidence / per_run

```json
[
  {
    "repetition": 1,
    "metrics": {
      "recall_at_1": 0.9821428571428571,
      "recall_at_3": 1.0,
      "hit_at_1": 1,
      "hit_at_3": 1,
      "mrr_at_3": 1.0
    },
    "delta": {
      "recall_at_1": 0.0714285714285714,
      "recall_at_3": 0.0,
      "hit_at_1": 0.0714285714285714,
      "hit_at_3": 0,
      "mrr_at_3": 0.0357142857142857
    },
    "case_counts": {
      "improved": 2,
      "unchanged": 26,
      "regressed": 0,
      "both_failed": 0
    },
    "top1_fixed_count": 2,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 2,
    "first_gold_rank_regressed_count": 0
  },
  {
    "repetition": 2,
    "metrics": {
      "recall_at_1": 0.9821428571428571,
      "recall_at_3": 1.0,
      "hit_at_1": 1,
      "hit_at_3": 1,
      "mrr_at_3": 1.0
    },
    "delta": {
      "recall_at_1": 0.0714285714285714,
      "recall_at_3": 0.0,
      "hit_at_1": 0.0714285714285714,
      "hit_at_3": 0,
      "mrr_at_3": 0.0357142857142857
    },
    "case_counts": {
      "improved": 2,
      "unchanged": 26,
      "regressed": 0,
      "both_failed": 0
    },
    "top1_fixed_count": 2,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 2,
    "first_gold_rank_regressed_count": 0
  },
  {
    "repetition": 3,
    "metrics": {
      "recall_at_1": 0.9821428571428571,
      "recall_at_3": 1.0,
      "hit_at_1": 1,
      "hit_at_3": 1,
      "mrr_at_3": 1.0
    },
    "delta": {
      "recall_at_1": 0.0714285714285714,
      "recall_at_3": 0.0,
      "hit_at_1": 0.0714285714285714,
      "hit_at_3": 0,
      "mrr_at_3": 0.0357142857142857
    },
    "case_counts": {
      "improved": 2,
      "unchanged": 26,
      "regressed": 0,
      "both_failed": 0
    },
    "top1_fixed_count": 2,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 2,
    "first_gold_rank_regressed_count": 0
  }
]
```

## prompt_v2_specific_evidence / metric_statistics

```json
{
  "recall_at_1": {
    "mean": 0.9821428571428571,
    "min": 0.9821428571428571,
    "max": 0.9821428571428571,
    "population_variance": 0.0
  },
  "recall_at_3": {
    "mean": 1.0,
    "min": 1.0,
    "max": 1.0,
    "population_variance": 0.0
  },
  "hit_at_1": {
    "mean": 1,
    "min": 1,
    "max": 1,
    "population_variance": 0
  },
  "hit_at_3": {
    "mean": 1,
    "min": 1,
    "max": 1,
    "population_variance": 0
  },
  "mrr_at_3": {
    "mean": 1.0,
    "min": 1.0,
    "max": 1.0,
    "population_variance": 0.0
  }
}
```

## prompt_v2_specific_evidence / hard_negative

```json
{
  "positive_denominator": 5,
  "per_run": [
    {
      "recall_at_1": 1.0,
      "hit_at_1": 1,
      "mrr_at_3": 1.0
    },
    {
      "recall_at_1": 1.0,
      "hit_at_1": 1,
      "mrr_at_3": 1.0
    },
    {
      "recall_at_1": 1.0,
      "hit_at_1": 1,
      "mrr_at_3": 1.0
    }
  ],
  "mean": {
    "recall_at_1": 1.0,
    "hit_at_1": 1,
    "mrr_at_3": 1.0
  },
  "population_variance": {
    "recall_at_1": 0.0,
    "hit_at_1": 0,
    "mrr_at_3": 0.0
  }
}
```

## prompt_v2_specific_evidence / stability

```json
{
  "identical_ranking_count": 24,
  "changed_ranking_count": 4,
  "incomplete_count": 0
}
```

## prompt_v2_specific_evidence / output_length_changes

```json
[
  "rag-dev.q030"
]
```

## prompt_v2_specific_evidence / validation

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

## prompt_v2_specific_evidence / tokens

```json
{
  "input_tokens": 40446,
  "output_tokens": 458,
  "total_tokens": 40904,
  "missing_usage_count": 0
}
```

## Paired regression guards

```json
[
  {
    "repetition": 1,
    "top1_fixed_count": 1,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 1,
    "first_gold_rank_regressed_count": 0,
    "recall_at_3_loss_count": 0
  },
  {
    "repetition": 2,
    "top1_fixed_count": 1,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 1,
    "first_gold_rank_regressed_count": 0,
    "recall_at_3_loss_count": 0
  },
  {
    "repetition": 3,
    "top1_fixed_count": 1,
    "top1_regressed_count": 0,
    "first_gold_rank_improved_count": 1,
    "first_gold_rank_regressed_count": 0,
    "recall_at_3_loss_count": 0
  }
]
```

## Case-level paired diff

| Case | Run | V1 rank | V2 rank | Change | Gold Top3 V1/V2 |
|---|---:|---:|---:|---|---|
| rag-dev.q001 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q002 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q003 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q004 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q006 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q007 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q008 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q009 | 1 | 1 | 1 | unchanged | 2/2 |
| rag-dev.q010 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q011 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q013 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q014 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q015 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q016 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q017 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q018 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q019 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q020 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q022 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q023 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q024 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q027 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q028 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q029 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q030 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q031 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q032 | 1 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q033 | 1 | 2 | 1 | improved | 1/1 |
| rag-dev.q001 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q002 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q003 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q004 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q006 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q007 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q008 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q009 | 2 | 1 | 1 | unchanged | 2/2 |
| rag-dev.q010 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q011 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q013 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q014 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q015 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q016 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q017 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q018 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q019 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q020 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q022 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q023 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q024 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q027 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q028 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q029 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q030 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q031 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q032 | 2 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q033 | 2 | 2 | 1 | improved | 1/1 |
| rag-dev.q001 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q002 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q003 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q004 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q006 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q007 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q008 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q009 | 3 | 1 | 1 | unchanged | 2/2 |
| rag-dev.q010 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q011 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q013 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q014 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q015 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q016 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q017 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q018 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q019 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q020 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q022 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q023 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q024 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q027 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q028 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q029 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q030 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q031 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q032 | 3 | 1 | 1 | unchanged | 1/1 |
| rag-dev.q033 | 3 | 2 | 1 | improved | 1/1 |

## Unanswerable / limitations

See unanswerable_pairs.json and each arm's unanswerable_behavior.
No abstention threshold; ranking promotion is not answerability or measured confidence.
Small development set, three repetitions, model alias and server cache limitations; no held-out generalization or generation accuracy claim.
Logical API calls recorded; SDK internal transport retry count and monetary pricing not measured.
Prompt templates and SHA256 in prompts.json; actual rendered messages saved in raw_records.jsonl.
