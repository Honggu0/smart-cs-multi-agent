"""Synthetic arithmetic and failure tests; no business gold approval or model quality."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from eval.metrics.retrieval import aggregate, case_metrics, summarize
from eval.retrieval.dataset import GoldReviewRequired, load_dataset, require_human_review
from eval.retrieval.run import compare_runs, run_retrieval, verify
from eval.retrieval.schemas import Query
from eval.run import ROOT
from memory.embeddings import DeterministicTestEmbeddingProvider

DATASET = ROOT / "eval/datasets/rag-dev-v1"


class RetrievalMetricTests(unittest.TestCase):
    def test_retrieval_multiple_relevant_denominator_and_rank(self):
        result = case_metrics(["irrelevant", "a", "b"], ["a", "b"])
        self.assertEqual(result["recall_at_1"], 0)
        self.assertEqual(result["recall_at_3"], 1)
        self.assertEqual(result["reciprocal_rank"], 0.5)
        self.assertFalse(result["hit_at_1"])
        self.assertTrue(result["hit_at_3"])
        self.assertEqual(case_metrics(["a"], ["a", "b"])["recall_at_1"], 0.5)

    def test_retrieval_no_hit_and_empty_candidates(self):
        for retrieved in [[], ["wrong"]]:
            with self.subTest(case_id=f"retrieval.no_hit.{retrieved}"):
                result = case_metrics(retrieved, ["gold"])
                self.assertEqual(result["reciprocal_rank"], 0)
                self.assertIsNone(result["first_relevant_rank"])
                self.assertEqual(result["recall_at_5"], 0)

    def test_retrieval_unanswerable_not_silently_counted_zero(self):
        negative = {"answerable": False, **case_metrics(["anything"], [])}
        positive = {"answerable": True, **case_metrics(["gold"], ["gold"])}
        result = aggregate([positive, negative])
        self.assertEqual(result["metrics"]["recall_at_5"], 1)
        self.assertEqual(result["unanswerable_excluded_count"], 1)
        self.assertIsNone(aggregate([negative])["metrics"]["reciprocal_rank"])

    def test_retrieval_duplicate_document_candidates_rejected(self):
        with self.assertRaises(ValueError):
            case_metrics(["a", "a"], ["a"])

    def test_retrieval_mrr_cutoff_is_explicit(self):
        metrics = case_metrics(["a", "b", "c", "d", "e", "gold"], ["gold"])
        self.assertEqual(metrics["reciprocal_rank"], 0)
        self.assertIsNone(metrics["first_relevant_rank"])

    def test_retrieval_breakdowns_preserve_denominators(self):
        rows = [
            {
                "answerable": True,
                "category": "toy",
                "difficulty": "easy",
                "query_type": "synonym",
                **case_metrics(["a"], ["a"]),
            }
        ]
        result = summarize(rows)
        self.assertEqual(result["groups"]["category"]["toy"]["answerable_count"], 1)
        self.assertEqual(result["groups"]["difficulty"]["easy"]["metrics"]["hit_at_1"], 1)


class RetrievalDatasetTests(unittest.TestCase):
    def test_retrieval_frozen_candidate_data_does_not_claim_review(self):
        manifest, docs, queries = load_dataset(DATASET)
        self.assertGreater(len(docs), 5)
        self.assertEqual(manifest.review_status, "pending_human_review")
        self.assertEqual(manifest.gold_status, "candidate_not_gold")
        self.assertEqual(len({q.query_type for q in queries}), 9)
        with self.assertRaises(GoldReviewRequired):
            require_human_review(manifest)

    def test_retrieval_gold_answerability_schema_is_strict(self):
        _, _, queries = load_dataset(DATASET)
        row = queries[0].model_dump()
        for change in [
            {"answerable": "true"},
            {"relevant_doc_ids": []},
            {"relevant_doc_ids": ["a", "a"]},
            {"extra": True},
        ]:
            with self.subTest(case_id=f"retrieval.query_schema.{change}"):
                with self.assertRaises(ValueError):
                    Query.model_validate({**row, **change})

    def test_retrieval_dataset_mutation_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            copied = Path(folder)
            for name in ["manifest.json", "corpus.jsonl", "queries.jsonl"]:
                (copied / name).write_bytes((DATASET / name).read_bytes())
            with (copied / "queries.jsonl").open("a", encoding="utf-8") as stream:
                stream.write("\n")
            with self.assertRaises(ValueError):
                load_dataset(copied)

    def test_retrieval_review_hash_mismatch_rejected(self):
        manifest, _, _ = load_dataset(DATASET)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "toy-review.json"
            path.write_text(
                json.dumps(
                    {
                        "reviewer_type": "human",
                        "reviewer": "synthetic unit-test attestation only",
                        "status": "approved",
                        "reviewed_at": "unit-test",
                        "dataset_version": manifest.dataset_version,
                        "corpus_sha256": "wrong",
                        "queries_sha256": manifest.queries_sha256,
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(GoldReviewRequired):
                require_human_review(manifest, path)


class RetrievalExecutionTests(unittest.TestCase):
    def test_retrieval_dependency_failure_retained_without_error_text(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            with patch.object(
                DeterministicTestEmbeddingProvider,
                "embed_documents",
                side_effect=RuntimeError("fixture secret-like failure text"),
            ):
                with self.assertRaises(RuntimeError):
                    run_retrieval(
                        "failure", DATASET, DeterministicTestEmbeddingProvider(), output_root=root
                    )
            self.assertEqual(verify(root / "failure")["status"], "failed")
            self.assertNotIn("secret-like", (root / "failure/failure.json").read_text("utf-8"))

    def test_retrieval_raw_run_excludes_llm_paths_and_does_not_score_draft(self):
        with (
            tempfile.TemporaryDirectory() as temporary,
            patch(
                "agents.knowledge_rag.KnowledgeRAGAgent.process",
                side_effect=AssertionError("Graph contamination"),
            ),
        ):
            root = Path(temporary)
            result = run_retrieval(
                "raw", DATASET, DeterministicTestEmbeddingProvider(), output_root=root
            )
            self.assertEqual(result["status"], "pending_human_review")
            self.assertEqual(result["document_batch_count"], 1)
            self.assertEqual(result["query_embed_count"], result["query_count"])
            self.assertFalse(result["experiment_controls"]["query_rewrite"])
            self.assertFalse(result["experiment_controls"]["reranker"])
            self.assertFalse(result["experiment_controls"]["answer_generation"])
            self.assertEqual(result["dataset_identity"]["corpus_count"], result["document_count"])
            verify(root / "raw")
            predictions = json.loads((root / "raw/predictions.json").read_text("utf-8"))
            self.assertTrue(all(row["gold_doc_ids"] is None for row in predictions))
            self.assertTrue(all("hit_at_5" not in row for row in predictions))
            with self.assertRaises(FileExistsError):
                run_retrieval(
                    "raw", DATASET, DeterministicTestEmbeddingProvider(), output_root=root
                )
            with self.assertRaises(GoldReviewRequired):
                run_retrieval(
                    "scored",
                    DATASET,
                    DeterministicTestEmbeddingProvider(),
                    score=True,
                    output_root=root,
                )
            self.assertFalse((root / "scored").exists())

    def test_retrieval_raw_candidate_replay_is_reproducible(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ["first", "second"]:
                run_retrieval(name, DATASET, DeterministicTestEmbeddingProvider(), output_root=root)
            self.assertEqual(
                (root / "first/predictions.json").read_bytes(),
                (root / "second/predictions.json").read_bytes(),
            )
            with self.assertRaises(ValueError):
                compare_runs("cannot-compare", root / "first", root / "second", output_root=root)

    def test_retrieval_artifact_tampering_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run_retrieval("raw", DATASET, DeterministicTestEmbeddingProvider(), output_root=root)
            (root / "raw/errors.json").write_text("modified", encoding="utf-8")
            with self.assertRaises(ValueError):
                verify(root / "raw")
