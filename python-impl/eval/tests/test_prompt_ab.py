"""Prompt isolation, production equivalence and conservative comparison tests."""

import hashlib
import unittest

from eval.fixtures.fake_llm import FakeLLM
from eval.retrieval.prompt_ab import (
    HUMAN_TEMPLATE,
    V1_SYSTEM,
    VARIANTS,
    PromptAdapter,
    compare,
    definitions,
)
from eval.retrieval.reranker_ab import rerank_case
from eval.retrieval.schemas import Query
from eval.safety import offline_execution


def toy_query():
    return Query(
        case_id="toy.direct",
        query="specific rule?",
        relevant_doc_ids=["a"],
        answerable=True,
        category="toy",
        difficulty="hard",
        query_type="hard_negative",
        source="synthetic_reviewed",
        review_status="reviewed",
        reviewer_note="temporary toy fixture",
    )


def records(a, b):
    return [
        {
            "case_id": "toy.direct",
            "variant": variant,
            "repetition": i,
            "answerable": True,
            "final_doc_ids": ids,
            "status": "success",
            "fallback_used": False,
            "invalid_output": False,
            "duplicate_count": 0,
        }
        for i in range(1, 4)
        for variant, ids in zip(VARIANTS, (a, b))
    ]


class PromptAblationTests(unittest.IsolatedAsyncioTestCase):
    async def test_v1_byte_equivalent_to_actual_production_prompt(self):
        candidates = [
            {"doc_id": "a", "content": "long " * 100},
            {"doc_id": "b", "content": "short"},
        ]
        baseline, wrapped = FakeLLM(["1,0"]), FakeLLM(["1,0"])
        with offline_execution():
            original = await rerank_case(baseline, "question", candidates)
            adapter = PromptAdapter(wrapped, "prompt_v1", "question", candidates)
            result = await rerank_case(adapter, "question", candidates)
        self.assertEqual(baseline.calls[0]["messages"], wrapped.calls[0]["messages"])
        self.assertEqual(result["final_doc_ids"], original["final_doc_ids"])
        self.assertEqual(adapter.messages, original["messages"])

    async def test_v2_changes_only_system_not_candidates_or_contract(self):
        candidates = [{"doc_id": str(i), "content": str(i)} for i in range(5)]
        outputs = "-1,2,2,99,abc,0,4"
        results, calls = [], []
        with offline_execution():
            for variant in VARIANTS:
                llm = FakeLLM([outputs])
                adapter = PromptAdapter(llm, variant, "question", candidates)
                results.append(await rerank_case(adapter, "question", candidates))
                calls.append(llm.calls[0]["messages"])
        for field in (
            "selected_indices",
            "invalid_indices",
            "invalid_tokens",
            "duplicate_count",
            "fallback_used",
            "final_doc_ids",
        ):
            self.assertEqual(results[0][field], results[1][field])
        self.assertEqual(calls[0][1], calls[1][1])
        self.assertNotEqual(calls[0][0], calls[1][0])
        self.assertEqual(results[1]["final_doc_ids"], ["2", "0", "4"])

    async def test_prompt_drift_rejected_before_llm(self):
        from langchain_core.messages import HumanMessage, SystemMessage

        llm = FakeLLM([])
        adapter = PromptAdapter(llm, "prompt_v1", "question", [])
        with self.assertRaises(AssertionError):
            await adapter.ainvoke([SystemMessage(content=V1_SYSTEM), HumanMessage(content="drift")])
        self.assertFalse(llm.calls)

    async def test_fallback_remains_same_for_both_prompts(self):
        candidates = [{"doc_id": str(i), "content": str(i)} for i in range(5)]
        with offline_execution():
            for variant in VARIANTS:
                adapter = PromptAdapter(FakeLLM(["not indexes"]), variant, "question", candidates)
                result = await rerank_case(adapter, "question", candidates)
                self.assertTrue(result["fallback_used"])
                self.assertEqual(result["final_doc_ids"], ["0", "1", "2"])

    def test_definitions_no_gold_leak_and_full_text_hash(self):
        self.assertEqual(len(definitions()), 2)
        for definition in definitions().values():
            self.assertEqual(
                definition["sha256"],
                hashlib.sha256(definition["full_template_text"].encode("utf-8")).hexdigest(),
            )
            for banned in ("q033", "account-password", "security-lock", "rag-dev", "Gold"):
                self.assertNotIn(banned, definition["full_template_text"])
            self.assertEqual(definition["human_template"], HUMAN_TEMPLATE)

    def test_paired_comparison_hard_slice_and_no_best_run(self):
        result = compare(
            [toy_query()],
            {"toy.direct": {"retrieved_doc_ids": ["x", "a", "b"]}},
            records(["x", "a"], ["a", "x"]),
            3,
        )
        self.assertEqual(result["decision"], "prompt_v2_better")
        self.assertEqual(result["metric_delta"]["mrr_at_3"], 0.5)
        self.assertTrue(all(g["top1_fixed_count"] == 1 for g in result["regression_guards"]))
        self.assertEqual(result["arms"]["prompt_v1"]["hard_negative"]["positive_denominator"], 1)
        self.assertEqual(
            result["arms"]["prompt_v2_specific_evidence"]["hard_negative"]["mean"]["mrr_at_3"], 1
        )

    def test_missing_duplicate_or_failed_run_never_scores(self):
        for kind in ("missing", "duplicate", "failed"):
            rows = records(["x", "a"], ["a", "x"])
            if kind == "missing":
                rows.pop()
            elif kind == "duplicate":
                rows[-1] = rows[0]
            else:
                rows[-1]["status"] = "dependency_error"
            result = compare(
                [toy_query()], {"toy.direct": {"retrieved_doc_ids": ["x", "a", "b"]}}, rows, 3
            )
            self.assertIsNone(result["metric_delta"])
            self.assertIsNone(result["arms"]["prompt_v1"]["reranker_mean_metrics"])
            self.assertEqual(result["decision"], "inconclusive")

    def test_regression_blocks_better_and_unanswerable_excluded(self):
        query = toy_query()
        unanswerable = query.model_copy(
            update={"case_id": "toy.none", "answerable": False, "relevant_doc_ids": []}
        )
        rows = records(["a", "x"], ["x", "a"])
        rows += [{**r, "case_id": "toy.none", "answerable": False} for r in rows]
        result = compare(
            [query, unanswerable],
            {
                "toy.direct": {"retrieved_doc_ids": ["a", "x"]},
                "toy.none": {"retrieved_doc_ids": ["a", "x"]},
            },
            rows,
            3,
        )
        self.assertEqual(result["decision"], "prompt_v2_worse")
        self.assertEqual(result["arms"]["prompt_v1"]["positive_denominator"], 1)
        self.assertEqual(len(result["unanswerable_pairs"]), 3)
        self.assertTrue(all(g["top1_regressed_count"] == 1 for g in result["regression_guards"]))

    def test_one_fix_cannot_hide_another_top1_regression(self):
        first = toy_query()
        second = first.model_copy(update={"case_id": "toy.second", "relevant_doc_ids": ["b"]})
        rows = records(["x", "a"], ["a", "x"])
        for repetition in range(1, 4):
            for variant, ids in zip(VARIANTS, (["b", "x"], ["x", "b"])):
                rows.append(
                    {
                        **rows[0],
                        "case_id": second.case_id,
                        "repetition": repetition,
                        "variant": variant,
                        "final_doc_ids": ids,
                    }
                )
        result = compare(
            [first, second],
            {
                "toy.direct": {"retrieved_doc_ids": ["x", "a"]},
                "toy.second": {"retrieved_doc_ids": ["b", "x"]},
            },
            rows,
            3,
        )
        self.assertEqual(result["decision"], "inconclusive")
        self.assertTrue(
            all(
                g["top1_fixed_count"] == 1 and g["top1_regressed_count"] == 1
                for g in result["regression_guards"]
            )
        )


if __name__ == "__main__":
    unittest.main()
