"""Engineering tests for the isolated reranker ablation, not LLM quality results."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from agents.knowledge_rag import KnowledgeRAGAgent
from eval.fixtures.fake_llm import FakeLLM
from eval.retrieval.reranker_ab import (
    NoRetrieval,
    analyze,
    decision,
    load_inputs,
    ranking_metrics,
    rerank_case,
    run,
)
from eval.retrieval.schemas import Query
from eval.run import ROOT
from eval.safety import offline_execution


def query():
    return Query(
        case_id="toy.multi",
        query="two facts",
        relevant_doc_ids=["a", "b"],
        answerable=True,
        category="toy",
        difficulty="hard",
        query_type="multi_fact",
        source="synthetic_reviewed",
        review_status="reviewed",
        reviewer_note="Temporary unit fixture, not benchmark gold",
    )


def records(rankings):
    return [
        {
            "case_id": "toy.multi",
            "answerable": True,
            "repetition": i,
            "final_doc_ids": ids,
            "status": "success",
            "fallback_used": False,
            "invalid_output": False,
            "duplicate_count": 0,
        }
        for i, ids in enumerate(rankings, 1)
    ]


class RerankerAblationTests(unittest.IsolatedAsyncioTestCase):
    def test_shared_depth_and_multi_gold(self):
        row = ranking_metrics(["x", "a", "y", "b"], ["a", "b"])
        self.assertEqual(row["recall_at_3"], 0.5)
        self.assertEqual(row["mrr_at_3"], 0.5)
        self.assertEqual(ranking_metrics(["x", "y", "z", "a"], ["a"])["mrr_at_3"], 0)
        self.assertIsNone(ranking_metrics(["x"], [])["recall_at_1"])
        with self.assertRaises(ValueError):
            ranking_metrics(["x", "x"], ["a"])

    def test_loss_stability_and_all_repetitions(self):
        rows = records([["a", "b", "x"], ["a", "x", "y"], ["a", "b", "x"]])
        result = analyze([query()], {"toy.multi": {"retrieved_doc_ids": ["a", "x", "b"]}}, rows, 3)
        self.assertAlmostEqual(result["reranker_mean_metrics"]["recall_at_3"], 5 / 6)
        self.assertTrue(result["case_diffs"][1]["multi_fact_coverage_loss"])
        self.assertEqual(result["stability"]["changed_ranking_count"], 1)
        self.assertEqual(result["decision"], "reranker_harmful")
        self.assertGreater(result["metric_statistics"]["recall_at_3"]["population_variance"], 0)

    def test_incomplete_run_never_releases_after_metrics(self):
        result = analyze(
            [query()],
            {"toy.multi": {"retrieved_doc_ids": ["a", "b", "x"]}},
            records([["a", "b", "x"]]),
            3,
        )
        self.assertIsNone(result["reranker_mean_metrics"])
        self.assertIsNone(result["per_run"][0]["metrics"])
        self.assertEqual(result["decision"], "inconclusive")

    def test_decision_includes_coverage_not_only_first_rank(self):
        self.assertEqual(decision({"rank": 0.1, "coverage": -0.1}), "inconclusive")
        self.assertEqual(decision({"rank": 0.0, "coverage": 0.0}), "reranker_neutral")
        self.assertEqual(decision({"rank": 0.1, "coverage": 0.0}), "reranker_helpful")

    async def test_actual_production_method_observer_and_boundary(self):
        candidates = [{"doc_id": str(i), "content": f"candidate {i}"} for i in range(5)]
        llm = FakeLLM(["-1,4,4,99,abc,0,2,3"])
        with offline_execution():
            result = await rerank_case(llm, "query", candidates)
        self.assertEqual(result["final_doc_ids"], ["4", "0", "2"])
        self.assertEqual(result["invalid_indices"], (-1, 99))
        self.assertEqual(result["invalid_tokens"], ("abc",))
        self.assertEqual(result["duplicate_count"], 1)
        self.assertEqual(result["llm_call_count"], 1)
        self.assertFalse(result["fallback_used"])
        self.assertIn("candidate 0", result["messages"][1]["content"])
        llm.assert_consumed()

    async def test_actual_fallback_and_dependency_exception_separate(self):
        candidates = [{"doc_id": str(i), "content": str(i)} for i in range(5)]
        with offline_execution():
            result = await rerank_case(FakeLLM(["abc"]), "query", candidates)
            self.assertTrue(result["fallback_used"])
            self.assertEqual(result["final_doc_ids"], ["0", "1", "2"])
            with self.assertRaises(RuntimeError):
                await rerank_case(FakeLLM([RuntimeError("dependency")]), "query", candidates)

    def test_frozen_live_inputs_and_no_retrieval(self):
        baseline = ROOT / "eval/runs/rag-reviewed-ab-v1"
        frozen_identity = json.loads(
            (baseline / "semantic_retrieval_manifest.json").read_text("utf-8")
        )["production_identity"]
        # This archive describes older production code. The live gate must still
        # reject it; use its explicit identity only to unit-test the archive loader.
        from eval.run import production_identity

        if production_identity() != frozen_identity:
            with self.assertRaisesRegex(ValueError, "Production differs"):
                load_inputs(ROOT / "eval/datasets/rag-dev-v1-reviewed", baseline)
        with patch("eval.retrieval.reranker_ab.production_identity", return_value=frozen_identity):
            manifest, docs, queries, rows, _ = load_inputs(
                ROOT / "eval/datasets/rag-dev-v1-reviewed", baseline
            )
        self.assertEqual(manifest.query_count, 36)
        self.assertEqual(sum(q.answerable for q in queries), 28)
        self.assertEqual(len(docs), 20)
        self.assertTrue(all(len(row["retrieved_doc_ids"]) == 5 for row in rows.values()))
        agent = KnowledgeRAGAgent(FakeLLM([]), NoRetrieval())
        with self.assertRaises(AssertionError):
            agent.long_term_memory.search("forbidden")

    def test_baseline_hash_tampering_refused(self):
        baseline = ROOT / "eval/runs/rag-reviewed-ab-v1"
        with TemporaryDirectory() as temporary:
            copied = Path(temporary)
            for path in baseline.iterdir():
                if path.is_file():
                    (copied / path.name).write_bytes(path.read_bytes())
            path = copied / "semantic_predictions.json"
            rows = json.loads(path.read_text("utf-8"))
            rows[0]["retrieved_doc_ids"].reverse()
            path.write_text(json.dumps(rows), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_inputs(ROOT / "eval/datasets/rag-dev-v1-reviewed", copied)

    async def test_failed_real_dependency_keeps_sealed_unscored_artifact(self):
        frozen_identity = json.loads(
            (ROOT / "eval/runs/rag-reviewed-ab-v1/semantic_retrieval_manifest.json").read_text(
                "utf-8"
            )
        )["production_identity"]
        with (
            TemporaryDirectory() as temporary,
            offline_execution(),
            patch("eval.retrieval.reranker_ab.production_identity", return_value=frozen_identity),
        ):
            folder = await run(
                "toy-runtime-failure",
                ROOT / "eval/datasets/rag-dev-v1-reviewed",
                ROOT / "eval/runs/rag-reviewed-ab-v1",
                3,
                FakeLLM([RuntimeError("unit-test dependency exception")]),
                {"model": "unit-test-double"},
                Path(temporary),
            )
            result = json.loads((folder / "result.json").read_text("utf-8"))
            self.assertIsNone(result["reranker_mean_metrics"])
            self.assertEqual(result["decision"], "inconclusive")
            self.assertEqual(result["validation"]["dependency_errors"], 1)
            raw = json.loads((folder / "raw_records.jsonl").read_text("utf-8"))
            self.assertEqual(raw["llm_call_count"], 1)
            self.assertEqual(raw["exception_type"], "RuntimeError")
            self.assertNotIn("unit-test dependency exception", json.dumps(raw))


if __name__ == "__main__":
    unittest.main()
