# Phase 15 — Retrieval Abstention Gate Evaluation

Decision: **simple_threshold_insufficient**

Development held-out split, not a blind independent benchmark. No production changes or new model calls.

## Selected calibration-only gate

```json
{
  "signal": "top1_score",
  "threshold": 0.545205295085907,
  "sample_count": 18,
  "answerable_count": 14,
  "unanswerable_count": 4,
  "answerable_accept_rate": 1.0,
  "unanswerable_reject_rate": 0.5,
  "false_abstention_count": 0,
  "false_accept_count": 2,
  "false_abstention_rate": 0.0,
  "false_acceptance_rate": 0.5,
  "balanced_accuracy": 0.75,
  "feasible": true
}
```

## Held-out evaluation

```json
{
  "sample_count": 18,
  "answerable_count": 14,
  "unanswerable_count": 4,
  "answerable_accept_rate": 1.0,
  "unanswerable_reject_rate": 0.25,
  "false_abstention_count": 0,
  "false_accept_count": 3,
  "false_abstention_rate": 0.0,
  "false_acceptance_rate": 0.75,
  "balanced_accuracy": 0.625
}
```

## Complete calibration sweep

| Signal | Threshold | Answerable accept | Unanswerable reject | False abstention | False accept | Feasible |
|---|---:|---:|---:|---:|---:|---|
| top1_score | 0.5066567659378051 | 1.0 | 0.0 | 0 | 4 | True |
| top1_score | 0.5066567659378052 | 1.0 | 0.0 | 0 | 4 | True |
| top1_score | 0.513945996761322 | 1.0 | 0.25 | 0 | 3 | True |
| top1_score | 0.545205295085907 | 1.0 | 0.5 | 0 | 2 | True |
| top1_score | 0.5539186000823975 | 0.9285714285714286 | 0.5 | 1 | 2 | False |
| top1_score | 0.5761373043060303 | 0.8571428571428571 | 0.5 | 2 | 2 | False |
| top1_score | 0.6061767339706421 | 0.8571428571428571 | 0.75 | 2 | 1 | False |
| top1_score | 0.6206161379814148 | 0.7857142857142857 | 0.75 | 3 | 1 | False |
| top1_score | 0.636069655418396 | 0.7857142857142857 | 1.0 | 3 | 0 | False |
| top1_score | 0.6530877351760864 | 0.7142857142857143 | 1.0 | 4 | 0 | False |
| top1_score | 0.6598842144012451 | 0.6428571428571429 | 1.0 | 5 | 0 | False |
| top1_score | 0.6748431324958801 | 0.5714285714285714 | 1.0 | 6 | 0 | False |
| top1_score | 0.6752938032150269 | 0.5 | 1.0 | 7 | 0 | False |
| top1_score | 0.7029297947883606 | 0.42857142857142855 | 1.0 | 8 | 0 | False |
| top1_score | 0.7069449424743652 | 0.35714285714285715 | 1.0 | 9 | 0 | False |
| top1_score | 0.7080528140068054 | 0.2857142857142857 | 1.0 | 10 | 0 | False |
| top1_score | 0.7484588027000427 | 0.21428571428571427 | 1.0 | 11 | 0 | False |
| top1_score | 0.7574684619903564 | 0.14285714285714285 | 1.0 | 12 | 0 | False |
| top1_score | 0.781654953956604 | 0.07142857142857142 | 1.0 | 13 | 0 | False |
| top1_score | 0.7816549539566041 | 0.0 | 1.0 | 14 | 0 | False |
| top1_top2_margin | 0.0051033496856689444 | 1.0 | 0.0 | 0 | 4 | True |
| top1_top2_margin | 0.005103349685668945 | 1.0 | 0.0 | 0 | 4 | True |
| top1_top2_margin | 0.008503139019012451 | 0.9285714285714286 | 0.0 | 1 | 4 | False |
| top1_top2_margin | 0.008834242820739746 | 0.8571428571428571 | 0.0 | 2 | 4 | False |
| top1_top2_margin | 0.010793328285217285 | 0.8571428571428571 | 0.25 | 2 | 3 | False |
| top1_top2_margin | 0.028325676918029785 | 0.8571428571428571 | 0.5 | 2 | 2 | False |
| top1_top2_margin | 0.058226704597473145 | 0.7857142857142857 | 0.5 | 3 | 2 | False |
| top1_top2_margin | 0.06281322240829468 | 0.7142857142857143 | 0.5 | 4 | 2 | False |
| top1_top2_margin | 0.07821092009544373 | 0.6428571428571429 | 0.5 | 5 | 2 | False |
| top1_top2_margin | 0.09047502279281616 | 0.6428571428571429 | 0.75 | 5 | 1 | False |
| top1_top2_margin | 0.10650879144668579 | 0.6428571428571429 | 1.0 | 5 | 0 | False |
| top1_top2_margin | 0.11062073707580566 | 0.5714285714285714 | 1.0 | 6 | 0 | False |
| top1_top2_margin | 0.12146145105361938 | 0.5 | 1.0 | 7 | 0 | False |
| top1_top2_margin | 0.12481689453125 | 0.42857142857142855 | 1.0 | 8 | 0 | False |
| top1_top2_margin | 0.15654146671295166 | 0.35714285714285715 | 1.0 | 9 | 0 | False |
| top1_top2_margin | 0.15831273794174194 | 0.2857142857142857 | 1.0 | 10 | 0 | False |
| top1_top2_margin | 0.16094458103179932 | 0.21428571428571427 | 1.0 | 11 | 0 | False |
| top1_top2_margin | 0.18022692203521729 | 0.14285714285714285 | 1.0 | 12 | 0 | False |
| top1_top2_margin | 0.20347043871879578 | 0.07142857142857142 | 1.0 | 13 | 0 | False |
| top1_top2_margin | 0.2034704387187958 | 0.0 | 1.0 | 14 | 0 | False |
| reranked_top1_original_similarity | 0.49586343765258784 | 1.0 | 0.0 | 0 | 4 | True |
| reranked_top1_original_similarity | 0.4958634376525879 | 1.0 | 0.0 | 0 | 4 | True |
| reranked_top1_original_similarity | 0.513945996761322 | 1.0 | 0.25 | 0 | 3 | True |
| reranked_top1_original_similarity | 0.545205295085907 | 1.0 | 0.5 | 0 | 2 | True |
| reranked_top1_original_similarity | 0.5488152503967285 | 0.9285714285714286 | 0.5 | 1 | 2 | False |
| reranked_top1_original_similarity | 0.5761373043060303 | 0.8571428571428571 | 0.5 | 2 | 2 | False |
| reranked_top1_original_similarity | 0.6061767339706421 | 0.8571428571428571 | 0.75 | 2 | 1 | False |
| reranked_top1_original_similarity | 0.611781895160675 | 0.7857142857142857 | 0.75 | 3 | 1 | False |
| reranked_top1_original_similarity | 0.636069655418396 | 0.7857142857142857 | 1.0 | 3 | 0 | False |
| reranked_top1_original_similarity | 0.6530877351760864 | 0.7142857142857143 | 1.0 | 4 | 0 | False |
| reranked_top1_original_similarity | 0.6598842144012451 | 0.6428571428571429 | 1.0 | 5 | 0 | False |
| reranked_top1_original_similarity | 0.6748431324958801 | 0.5714285714285714 | 1.0 | 6 | 0 | False |
| reranked_top1_original_similarity | 0.6752938032150269 | 0.5 | 1.0 | 7 | 0 | False |
| reranked_top1_original_similarity | 0.7029297947883606 | 0.42857142857142855 | 1.0 | 8 | 0 | False |
| reranked_top1_original_similarity | 0.7069449424743652 | 0.35714285714285715 | 1.0 | 9 | 0 | False |
| reranked_top1_original_similarity | 0.7080528140068054 | 0.2857142857142857 | 1.0 | 10 | 0 | False |
| reranked_top1_original_similarity | 0.7484588027000427 | 0.21428571428571427 | 1.0 | 11 | 0 | False |
| reranked_top1_original_similarity | 0.7574684619903564 | 0.14285714285714285 | 1.0 | 12 | 0 | False |
| reranked_top1_original_similarity | 0.781654953956604 | 0.07142857142857142 | 1.0 | 13 | 0 | False |
| reranked_top1_original_similarity | 0.7816549539566041 | 0.0 | 1.0 | 14 | 0 | False |

## evaluation_quality

```json
{
  "all_answerable_count": 14,
  "accepted_answerable_count": 14,
  "rejected_answerable_count": 0,
  "before_gate": {
    "recall_at_1": 0.9285714285714286,
    "recall_at_3": 1.0,
    "mrr_at_3": 0.9642857142857143
  },
  "accepted_only": {
    "recall_at_1": 0.9285714285714286,
    "recall_at_3": 1.0,
    "mrr_at_3": 0.9642857142857143
  },
  "rejected_only": {
    "recall_at_1": null,
    "recall_at_3": null,
    "mrr_at_3": null
  },
  "coverage_weighted_zero_for_abstentions": {
    "recall_at_1": 0.9285714285714286,
    "recall_at_3": 1.0,
    "mrr_at_3": 0.9642857142857143
  },
  "acceptance_by_slice": {
    "difficulty": {
      "easy": {
        "answerable_count": 3,
        "accepted_count": 3,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "hard": {
        "answerable_count": 6,
        "accepted_count": 6,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 0.8333333333333334,
          "recall_at_3": 1.0,
          "mrr_at_3": 0.9166666666666666
        }
      },
      "medium": {
        "answerable_count": 5,
        "accepted_count": 5,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      }
    },
    "category": {
      "account": {
        "answerable_count": 4,
        "accepted_count": 4,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "delivery": {
        "answerable_count": 1,
        "accepted_count": 1,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "invoice": {
        "answerable_count": 1,
        "accepted_count": 1,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "payment": {
        "answerable_count": 1,
        "accepted_count": 1,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "refund": {
        "answerable_count": 4,
        "accepted_count": 4,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "security": {
        "answerable_count": 2,
        "accepted_count": 2,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 0.5,
          "recall_at_3": 1.0,
          "mrr_at_3": 0.75
        }
      },
      "ticket": {
        "answerable_count": 1,
        "accepted_count": 1,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      }
    },
    "query_type": {
      "colloquial": {
        "answerable_count": 6,
        "accepted_count": 6,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "exact_wording": {
        "answerable_count": 1,
        "accepted_count": 1,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "hard_negative": {
        "answerable_count": 3,
        "accepted_count": 3,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 0.6666666666666666,
          "recall_at_3": 1.0,
          "mrr_at_3": 0.8333333333333334
        }
      },
      "near_duplicate_policy": {
        "answerable_count": 2,
        "accepted_count": 2,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "paraphrase": {
        "answerable_count": 1,
        "accepted_count": 1,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      },
      "professional_terminology": {
        "answerable_count": 1,
        "accepted_count": 1,
        "accept_rate": 1.0,
        "accepted_quality": {
          "recall_at_1": 1.0,
          "recall_at_3": 1.0,
          "mrr_at_3": 1.0
        }
      }
    }
  }
}
```

## false_abstentions

```json
[]
```

## false_acceptances

```json
[
  {
    "case_id": "rag-dev.q012",
    "query": "重置登录口令需要什么验证？",
    "answerable": false,
    "difficulty": "medium",
    "category": "account",
    "query_type": "synonym",
    "unanswerable_type": "policy-gap",
    "signals": {
      "top1_score": 0.5671722888946533,
      "top1_top2_margin": 0.03456223011016846,
      "reranked_top1_original_similarity": 0.5671722888946533
    },
    "reranked_top3": [
      "account-password",
      "account-phone",
      "security-lock"
    ],
    "ranking": {
      "first_gold_rank": null,
      "gold_count": 0,
      "gold_in_top1": 0,
      "gold_in_top3": 0,
      "recall_at_1": null,
      "recall_at_3": null,
      "hit_at_1": null,
      "hit_at_3": null,
      "mrr_at_3": null
    },
    "split": "evaluation",
    "gate_accepted": true
  },
  {
    "case_id": "rag-dev.q026",
    "query": "查工单进度",
    "answerable": false,
    "difficulty": "easy",
    "category": "ticket",
    "query_type": "exact_wording",
    "unanswerable_type": "requires-live-business-data",
    "signals": {
      "top1_score": 0.6465059518814087,
      "top1_top2_margin": 0.09980523586273193,
      "reranked_top1_original_similarity": 0.6465059518814087
    },
    "reranked_top3": [
      "ticket-track",
      "ticket-update",
      "delivery-track"
    ],
    "ranking": {
      "first_gold_rank": null,
      "gold_count": 0,
      "gold_in_top1": 0,
      "gold_in_top3": 0,
      "recall_at_1": null,
      "recall_at_3": null,
      "hit_at_1": null,
      "hit_at_3": null,
      "mrr_at_3": null
    },
    "split": "evaluation",
    "gate_accepted": true
  },
  {
    "case_id": "rag-dev.q035",
    "query": "我的真实订单现在到底退了多少钱？",
    "answerable": false,
    "difficulty": "hard",
    "category": "out_of_scope",
    "query_type": "unanswerable",
    "unanswerable_type": "requires-live-business-data",
    "signals": {
      "top1_score": 0.5480079650878906,
      "top1_top2_margin": 0.024817287921905518,
      "reranked_top1_original_similarity": 0.5480079650878906
    },
    "reranked_top3": [
      "refund-cancel",
      "refund-arrival",
      "refund-eligibility"
    ],
    "ranking": {
      "first_gold_rank": null,
      "gold_count": 0,
      "gold_in_top1": 0,
      "gold_in_top3": 0,
      "recall_at_1": null,
      "recall_at_3": null,
      "hit_at_1": null,
      "hit_at_3": null,
      "mrr_at_3": null
    },
    "split": "evaluation",
    "gate_accepted": true
  }
]
```

## focus_cases

```json
[
  {
    "case_id": "rag-dev.q005",
    "query": "申请退款已过去五天，可还没有审核通过，能按到账超时投诉吗？",
    "answerable": false,
    "difficulty": "hard",
    "category": "refund",
    "query_type": "hard_negative",
    "unanswerable_type": "policy-gap",
    "signals": {
      "top1_score": 0.6206161379814148,
      "top1_top2_margin": 0.008834242820739746,
      "reranked_top1_original_similarity": 0.611781895160675
    },
    "reranked_top3": [
      "refund-arrival",
      "refund-cancel",
      "refund-eligibility"
    ],
    "ranking": {
      "first_gold_rank": null,
      "gold_count": 0,
      "gold_in_top1": 0,
      "gold_in_top3": 0,
      "recall_at_1": null,
      "recall_at_3": null,
      "hit_at_1": null,
      "hit_at_3": null,
      "mrr_at_3": null
    },
    "split": "calibration",
    "gate_accepted": true
  },
  {
    "case_id": "rag-dev.q034",
    "query": "这家商城支持比特币提现吗？",
    "answerable": false,
    "difficulty": "hard",
    "category": "out_of_scope",
    "query_type": "unanswerable",
    "unanswerable_type": "out-of-scope",
    "signals": {
      "top1_score": 0.5066567659378052,
      "top1_top2_margin": 0.010793328285217285,
      "reranked_top1_original_similarity": 0.4958634376525879
    },
    "reranked_top3": [
      "payment-failed",
      "security-lock",
      "payment-duplicate"
    ],
    "ranking": {
      "first_gold_rank": null,
      "gold_count": 0,
      "gold_in_top1": 0,
      "gold_in_top3": 0,
      "recall_at_1": null,
      "recall_at_3": null,
      "hit_at_1": null,
      "hit_at_3": null,
      "mrr_at_3": null
    },
    "split": "calibration",
    "gate_accepted": false
  },
  {
    "case_id": "rag-dev.q035",
    "query": "我的真实订单现在到底退了多少钱？",
    "answerable": false,
    "difficulty": "hard",
    "category": "out_of_scope",
    "query_type": "unanswerable",
    "unanswerable_type": "requires-live-business-data",
    "signals": {
      "top1_score": 0.5480079650878906,
      "top1_top2_margin": 0.024817287921905518,
      "reranked_top1_original_similarity": 0.5480079650878906
    },
    "reranked_top3": [
      "refund-cancel",
      "refund-arrival",
      "refund-eligibility"
    ],
    "ranking": {
      "first_gold_rank": null,
      "gold_count": 0,
      "gold_in_top1": 0,
      "gold_in_top3": 0,
      "recall_at_1": null,
      "recall_at_3": null,
      "hit_at_1": null,
      "hit_at_3": null,
      "mrr_at_3": null
    },
    "split": "evaluation",
    "gate_accepted": true
  },
  {
    "case_id": "rag-dev.q036",
    "query": "明天某只股票会涨多少？",
    "answerable": false,
    "difficulty": "hard",
    "category": "out_of_scope",
    "query_type": "unanswerable",
    "unanswerable_type": "out-of-scope",
    "signals": {
      "top1_score": 0.2923342287540436,
      "top1_top2_margin": 0.013136833906173706,
      "reranked_top1_original_similarity": 0.2923342287540436
    },
    "reranked_top3": [
      "invoice-issue",
      "payment-coupon",
      "invoice-correct"
    ],
    "ranking": {
      "first_gold_rank": null,
      "gold_count": 0,
      "gold_in_top1": 0,
      "gold_in_top3": 0,
      "recall_at_1": null,
      "recall_at_3": null,
      "hit_at_1": null,
      "hit_at_3": null,
      "mrr_at_3": null
    },
    "split": "evaluation",
    "gate_accepted": false
  }
]
```

## unanswerable_types

```json
{
  "out-of-scope": {
    "count": 1,
    "rejected_count": 1,
    "case_ids": [
      "rag-dev.q036"
    ]
  },
  "policy-gap": {
    "count": 1,
    "rejected_count": 0,
    "case_ids": [
      "rag-dev.q012"
    ]
  },
  "requires-live-business-data": {
    "count": 2,
    "rejected_count": 0,
    "case_ids": [
      "rag-dev.q026",
      "rag-dev.q035"
    ]
  }
}
```

## repeat_sensitivity

```json
[
  {
    "repetition": 1,
    "fixed_threshold": 0.545205295085907,
    "held_out": {
      "sample_count": 18,
      "answerable_count": 14,
      "unanswerable_count": 4,
      "answerable_accept_rate": 1.0,
      "unanswerable_reject_rate": 0.25,
      "false_abstention_count": 0,
      "false_accept_count": 3,
      "false_abstention_rate": 0.0,
      "false_acceptance_rate": 0.75,
      "balanced_accuracy": 0.625
    },
    "quality": {
      "all_answerable_count": 14,
      "accepted_answerable_count": 14,
      "rejected_answerable_count": 0,
      "before_gate": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "accepted_only": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "rejected_only": {
        "recall_at_1": null,
        "recall_at_3": null,
        "mrr_at_3": null
      },
      "coverage_weighted_zero_for_abstentions": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "acceptance_by_slice": {
        "difficulty": {
          "easy": {
            "answerable_count": 3,
            "accepted_count": 3,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "hard": {
            "answerable_count": 6,
            "accepted_count": 6,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.8333333333333334,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.9166666666666666
            }
          },
          "medium": {
            "answerable_count": 5,
            "accepted_count": 5,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        },
        "category": {
          "account": {
            "answerable_count": 4,
            "accepted_count": 4,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "delivery": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "invoice": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "payment": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "refund": {
            "answerable_count": 4,
            "accepted_count": 4,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "security": {
            "answerable_count": 2,
            "accepted_count": 2,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.5,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.75
            }
          },
          "ticket": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        },
        "query_type": {
          "colloquial": {
            "answerable_count": 6,
            "accepted_count": 6,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "exact_wording": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "hard_negative": {
            "answerable_count": 3,
            "accepted_count": 3,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.6666666666666666,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.8333333333333334
            }
          },
          "near_duplicate_policy": {
            "answerable_count": 2,
            "accepted_count": 2,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "paraphrase": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "professional_terminology": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        }
      }
    }
  },
  {
    "repetition": 2,
    "fixed_threshold": 0.545205295085907,
    "held_out": {
      "sample_count": 18,
      "answerable_count": 14,
      "unanswerable_count": 4,
      "answerable_accept_rate": 1.0,
      "unanswerable_reject_rate": 0.25,
      "false_abstention_count": 0,
      "false_accept_count": 3,
      "false_abstention_rate": 0.0,
      "false_acceptance_rate": 0.75,
      "balanced_accuracy": 0.625
    },
    "quality": {
      "all_answerable_count": 14,
      "accepted_answerable_count": 14,
      "rejected_answerable_count": 0,
      "before_gate": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "accepted_only": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "rejected_only": {
        "recall_at_1": null,
        "recall_at_3": null,
        "mrr_at_3": null
      },
      "coverage_weighted_zero_for_abstentions": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "acceptance_by_slice": {
        "difficulty": {
          "easy": {
            "answerable_count": 3,
            "accepted_count": 3,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "hard": {
            "answerable_count": 6,
            "accepted_count": 6,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.8333333333333334,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.9166666666666666
            }
          },
          "medium": {
            "answerable_count": 5,
            "accepted_count": 5,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        },
        "category": {
          "account": {
            "answerable_count": 4,
            "accepted_count": 4,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "delivery": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "invoice": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "payment": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "refund": {
            "answerable_count": 4,
            "accepted_count": 4,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "security": {
            "answerable_count": 2,
            "accepted_count": 2,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.5,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.75
            }
          },
          "ticket": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        },
        "query_type": {
          "colloquial": {
            "answerable_count": 6,
            "accepted_count": 6,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "exact_wording": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "hard_negative": {
            "answerable_count": 3,
            "accepted_count": 3,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.6666666666666666,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.8333333333333334
            }
          },
          "near_duplicate_policy": {
            "answerable_count": 2,
            "accepted_count": 2,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "paraphrase": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "professional_terminology": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        }
      }
    }
  },
  {
    "repetition": 3,
    "fixed_threshold": 0.545205295085907,
    "held_out": {
      "sample_count": 18,
      "answerable_count": 14,
      "unanswerable_count": 4,
      "answerable_accept_rate": 1.0,
      "unanswerable_reject_rate": 0.25,
      "false_abstention_count": 0,
      "false_accept_count": 3,
      "false_abstention_rate": 0.0,
      "false_acceptance_rate": 0.75,
      "balanced_accuracy": 0.625
    },
    "quality": {
      "all_answerable_count": 14,
      "accepted_answerable_count": 14,
      "rejected_answerable_count": 0,
      "before_gate": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "accepted_only": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "rejected_only": {
        "recall_at_1": null,
        "recall_at_3": null,
        "mrr_at_3": null
      },
      "coverage_weighted_zero_for_abstentions": {
        "recall_at_1": 0.9285714285714286,
        "recall_at_3": 1.0,
        "mrr_at_3": 0.9642857142857143
      },
      "acceptance_by_slice": {
        "difficulty": {
          "easy": {
            "answerable_count": 3,
            "accepted_count": 3,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "hard": {
            "answerable_count": 6,
            "accepted_count": 6,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.8333333333333334,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.9166666666666666
            }
          },
          "medium": {
            "answerable_count": 5,
            "accepted_count": 5,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        },
        "category": {
          "account": {
            "answerable_count": 4,
            "accepted_count": 4,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "delivery": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "invoice": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "payment": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "refund": {
            "answerable_count": 4,
            "accepted_count": 4,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "security": {
            "answerable_count": 2,
            "accepted_count": 2,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.5,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.75
            }
          },
          "ticket": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        },
        "query_type": {
          "colloquial": {
            "answerable_count": 6,
            "accepted_count": 6,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "exact_wording": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "hard_negative": {
            "answerable_count": 3,
            "accepted_count": 3,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 0.6666666666666666,
              "recall_at_3": 1.0,
              "mrr_at_3": 0.8333333333333334
            }
          },
          "near_duplicate_policy": {
            "answerable_count": 2,
            "accepted_count": 2,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "paraphrase": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          },
          "professional_terminology": {
            "answerable_count": 1,
            "accepted_count": 1,
            "accept_rate": 1.0,
            "accepted_quality": {
              "recall_at_1": 1.0,
              "recall_at_3": 1.0,
              "mrr_at_3": 1.0
            }
          }
        }
      }
    }
  }
]
```

## Limitations

Only 14 answerable / 4 unanswerable evaluation examples; one negative changes rates by 25 percentage points.
Queries/corpus were already inspected in prior phases; split is a fixed development holdout, not blind external validation.
Near-duplicate topics may cross the answerability-stratified split. Scalar similarities are not calibrated answerability probabilities.
Accepted-only quality must be read with coverage and zero-for-abstentions quality. No classifier, extra LLM, generation or threshold deployment.
Unanswerable subtype annotations are diagnostic only and do not modify human Gold or threshold selection.
