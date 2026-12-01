# Reviewed embedding-only development A/B

Deterministic = deterministic synthetic baseline. Semantic = actual local SentenceTransformers.
Raw similarity scores are not evidence of cross-provider improvement.

| Metric | Deterministic | Semantic | Delta |
|---|---:|---:|---:|
| recall_at_1 | 0.0 | 0.9107142857142857 | 0.9107142857142857 |
| recall_at_3 | 0.10714285714285714 | 1.0 | 0.8928571428571429 |
| recall_at_5 | 0.2857142857142857 | 1.0 | 0.7142857142857143 |
| hit_at_1 | 0.0 | 0.9285714285714286 | 0.9285714285714286 |
| hit_at_3 | 0.10714285714285714 | 1.0 | 0.8928571428571429 |
| hit_at_5 | 0.2857142857142857 | 1.0 | 0.7142857142857143 |
| MRR@5 | 0.08333333333333334 | 0.9642857142857143 | 0.8809523809523809 |

## deterministic / category

| Group | sample_count | Positive denominator | Unanswerable excluded | Metrics |
|---|---:|---:|---:|---|
| account | 5 | 4 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.25, 'recall_at_5': 0.25, 'hit_at_1': 0.0, 'hit_at_3': 0.25, 'hit_at_5': 0.25, 'reciprocal_rank': 0.08333333333333333} |
| delivery | 5 | 3 | 2 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.6666666666666666, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.6666666666666666, 'reciprocal_rank': 0.13333333333333333} |
| invoice | 2 | 2 | 0 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.5, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.5, 'reciprocal_rank': 0.1} |
| out_of_scope | 3 | 0 | 3 | {'recall_at_1': None, 'recall_at_3': None, 'recall_at_5': None, 'hit_at_1': None, 'hit_at_3': None, 'hit_at_5': None, 'reciprocal_rank': None} |
| payment | 5 | 5 | 0 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.0, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.0, 'reciprocal_rank': 0.0} |
| refund | 10 | 9 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.2222222222222222, 'recall_at_5': 0.2222222222222222, 'hit_at_1': 0.0, 'hit_at_3': 0.2222222222222222, 'hit_at_5': 0.2222222222222222, 'reciprocal_rank': 0.1111111111111111} |
| security | 3 | 3 | 0 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.3333333333333333, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.3333333333333333, 'reciprocal_rank': 0.06666666666666667} |
| ticket | 3 | 2 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.5, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.5, 'reciprocal_rank': 0.1} |

## deterministic / difficulty

| Group | sample_count | Positive denominator | Unanswerable excluded | Metrics |
|---|---:|---:|---:|---|
| easy | 5 | 4 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.25, 'recall_at_5': 0.25, 'hit_at_1': 0.0, 'hit_at_3': 0.25, 'hit_at_5': 0.25, 'reciprocal_rank': 0.08333333333333333} |
| hard | 16 | 11 | 5 | {'recall_at_1': 0.0, 'recall_at_3': 0.09090909090909091, 'recall_at_5': 0.18181818181818182, 'hit_at_1': 0.0, 'hit_at_3': 0.09090909090909091, 'hit_at_5': 0.18181818181818182, 'reciprocal_rank': 0.06363636363636363} |
| medium | 15 | 13 | 2 | {'recall_at_1': 0.0, 'recall_at_3': 0.07692307692307693, 'recall_at_5': 0.38461538461538464, 'hit_at_1': 0.0, 'hit_at_3': 0.07692307692307693, 'hit_at_5': 0.38461538461538464, 'reciprocal_rank': 0.09999999999999999} |

## deterministic / query_type

| Group | sample_count | Positive denominator | Unanswerable excluded | Metrics |
|---|---:|---:|---:|---|
| colloquial | 10 | 9 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.1111111111111111, 'recall_at_5': 0.4444444444444444, 'hit_at_1': 0.0, 'hit_at_3': 0.1111111111111111, 'hit_at_5': 0.4444444444444444, 'reciprocal_rank': 0.1222222222222222} |
| exact_wording | 2 | 1 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.0, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.0, 'reciprocal_rank': 0.0} |
| hard_negative | 6 | 5 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.0, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.0, 'reciprocal_rank': 0.0} |
| multi_fact | 1 | 1 | 0 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.0, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.0, 'reciprocal_rank': 0.0} |
| near_duplicate_policy | 4 | 4 | 0 | {'recall_at_1': 0.0, 'recall_at_3': 0.25, 'recall_at_5': 0.5, 'hit_at_1': 0.0, 'hit_at_3': 0.25, 'hit_at_5': 0.5, 'reciprocal_rank': 0.175} |
| paraphrase | 5 | 5 | 0 | {'recall_at_1': 0.0, 'recall_at_3': 0.2, 'recall_at_5': 0.4, 'hit_at_1': 0.0, 'hit_at_3': 0.2, 'hit_at_5': 0.4, 'reciprocal_rank': 0.10666666666666666} |
| professional_terminology | 3 | 2 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.0, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.0, 'reciprocal_rank': 0.0} |
| synonym | 2 | 1 | 1 | {'recall_at_1': 0.0, 'recall_at_3': 0.0, 'recall_at_5': 0.0, 'hit_at_1': 0.0, 'hit_at_3': 0.0, 'hit_at_5': 0.0, 'reciprocal_rank': 0.0} |
| unanswerable | 3 | 0 | 3 | {'recall_at_1': None, 'recall_at_3': None, 'recall_at_5': None, 'hit_at_1': None, 'hit_at_3': None, 'hit_at_5': None, 'reciprocal_rank': None} |

## semantic / category

| Group | sample_count | Positive denominator | Unanswerable excluded | Metrics |
|---|---:|---:|---:|---|
| account | 5 | 4 | 1 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| delivery | 5 | 3 | 2 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| invoice | 2 | 2 | 0 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| out_of_scope | 3 | 0 | 3 | {'recall_at_1': None, 'recall_at_3': None, 'recall_at_5': None, 'hit_at_1': None, 'hit_at_3': None, 'hit_at_5': None, 'reciprocal_rank': None} |
| payment | 5 | 5 | 0 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| refund | 10 | 9 | 1 | {'recall_at_1': 0.8333333333333334, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 0.8888888888888888, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 0.9444444444444444} |
| security | 3 | 3 | 0 | {'recall_at_1': 0.6666666666666666, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 0.6666666666666666, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 0.8333333333333334} |
| ticket | 3 | 2 | 1 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |

## semantic / difficulty

| Group | sample_count | Positive denominator | Unanswerable excluded | Metrics |
|---|---:|---:|---:|---|
| easy | 5 | 4 | 1 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| hard | 16 | 11 | 5 | {'recall_at_1': 0.8636363636363636, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 0.9090909090909091, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 0.9545454545454546} |
| medium | 15 | 13 | 2 | {'recall_at_1': 0.9230769230769231, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 0.9230769230769231, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 0.9615384615384616} |

## semantic / query_type

| Group | sample_count | Positive denominator | Unanswerable excluded | Metrics |
|---|---:|---:|---:|---|
| colloquial | 10 | 9 | 1 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| exact_wording | 2 | 1 | 1 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| hard_negative | 6 | 5 | 1 | {'recall_at_1': 0.8, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 0.8, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 0.9} |
| multi_fact | 1 | 1 | 0 | {'recall_at_1': 0.5, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| near_duplicate_policy | 4 | 4 | 0 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| paraphrase | 5 | 5 | 0 | {'recall_at_1': 0.8, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 0.8, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 0.9} |
| professional_terminology | 3 | 2 | 1 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| synonym | 2 | 1 | 1 | {'recall_at_1': 1.0, 'recall_at_3': 1.0, 'recall_at_5': 1.0, 'hit_at_1': 1.0, 'hit_at_3': 1.0, 'hit_at_5': 1.0, 'reciprocal_rank': 1.0} |
| unanswerable | 3 | 0 | 3 | {'recall_at_1': None, 'recall_at_3': None, 'recall_at_5': None, 'hit_at_1': None, 'hit_at_3': None, 'hit_at_5': None, 'reciprocal_rank': None} |

## Case-level Gold rank diff

| Case | Before rank | After rank | Change |
|---|---:|---:|---|
| rag-dev.q001 | None | 1 | improved |
| rag-dev.q002 | 2 | 1 | improved |
| rag-dev.q003 | None | 1 | improved |
| rag-dev.q004 | None | 1 | improved |
| rag-dev.q005 | None | None | not_applicable_unanswerable |
| rag-dev.q006 | None | 2 | improved |
| rag-dev.q007 | 2 | 1 | improved |
| rag-dev.q008 | None | 1 | improved |
| rag-dev.q009 | None | 1 | improved |
| rag-dev.q010 | None | 1 | improved |
| rag-dev.q011 | None | 1 | improved |
| rag-dev.q012 | None | None | not_applicable_unanswerable |
| rag-dev.q013 | None | 1 | improved |
| rag-dev.q014 | 3 | 1 | improved |
| rag-dev.q015 | None | 1 | improved |
| rag-dev.q016 | None | 1 | improved |
| rag-dev.q017 | None | 1 | improved |
| rag-dev.q018 | None | 1 | improved |
| rag-dev.q019 | None | 1 | improved |
| rag-dev.q020 | None | 1 | improved |
| rag-dev.q021 | None | None | not_applicable_unanswerable |
| rag-dev.q022 | 5 | 1 | improved |
| rag-dev.q023 | None | 1 | improved |
| rag-dev.q024 | 5 | 1 | improved |
| rag-dev.q025 | None | None | not_applicable_unanswerable |
| rag-dev.q026 | None | None | not_applicable_unanswerable |
| rag-dev.q027 | None | 1 | improved |
| rag-dev.q028 | 5 | 1 | improved |
| rag-dev.q029 | 5 | 1 | improved |
| rag-dev.q030 | None | 1 | improved |
| rag-dev.q031 | None | 1 | improved |
| rag-dev.q032 | 5 | 1 | improved |
| rag-dev.q033 | None | 2 | improved |
| rag-dev.q034 | None | None | not_applicable_unanswerable |
| rag-dev.q035 | None | None | not_applicable_unanswerable |
| rag-dev.q036 | None | None | not_applicable_unanswerable |

## Human failure analysis queue

Inspect improved, both_failed and regressed cases with corpus evidence. Do not attribute every failure to embedding. Case groups are queues for human analysis, not automatic diagnoses.

Unanswerable queries excluded: 8. See unanswerable_behavior.json for per-provider nearest-neighbor scores. No threshold is applied.
