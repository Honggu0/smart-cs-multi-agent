"""Independent temporary toy fixtures test engineering/math, never live Gold quality."""

import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from eval.metrics.retrieval import case_metrics, summarize
from eval.retrieval import formal
from eval.retrieval.analysis import formal_analysis, rank_change
from eval.retrieval.dataset import GoldReviewRequired, load_dataset, require_reviewed_dataset
from eval.retrieval.evidence import raw_pair_diff, review_consistency, stability
from eval.retrieval.identity import model_identity, verified_model_runtime
from eval.retrieval.review import finalize_review, prepare_review
from eval.retrieval.run import reserve, run_retrieval, seal, verify
from eval.run import ROOT, production_identity, sha256
from memory.embeddings import DeterministicTestEmbeddingProvider


def toy_candidate(root):
    folder = root / "toy-candidate"
    folder.mkdir()
    docs = [
        {
            "doc_id": f"d{i}",
            "title": f"unit document {i}",
            "content": f"unit topic {i}",
            "category": "toy",
            "source": "synthetic_candidate",
        }
        for i in range(6)
    ]
    queries = [
        {
            "case_id": f"toy.q{i}",
            "query": f"unit query {i}",
            "relevant_doc_ids": gold,
            "answerable": bool(gold),
            "category": "toy",
            "difficulty": "easy" if i == 0 else "hard",
            "query_type": "multi_fact" if i == 0 else "unanswerable" if i == 2 else "synonym",
            "source": "synthetic_candidate",
        }
        for i, gold in enumerate((["d0", "d1"], ["d2"], []))
    ]
    for name, rows in (("corpus.jsonl", docs), ("queries.jsonl", queries)):
        (folder / name).write_text(
            "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
        )
    manifest = {
        "dataset_version": folder.name,
        "created_at": "unit-test",
        "source_type": "synthetic_candidate",
        "review_status": "pending_human_review",
        "corpus_sha256": sha256(folder / "corpus.jsonl"),
        "queries_sha256": sha256(folder / "queries.jsonl"),
        "corpus_count": 6,
        "query_count": 3,
        "purpose": "development_benchmark",
        "frozen": True,
        "gold_status": "candidate_not_gold",
    }
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    prepare_review(folder, root / "packet")
    packet = root / "packet/review.json"
    data = json.loads(packet.read_text("utf-8"))
    data.update(
        reviewer_identifier="simulated-unit-only",
        review_timestamp="2026-10-08T00:00:00+00:00",
        corpus_reviewed=True,
    )
    for row in data["queries"]:
        row.update(
            review_status="reviewed",
            reviewer_note="Simulated temporary unit decision, not human benchmark approval",
        )
        for key in row:
            if key.endswith("_checked"):
                row[key] = True
    packet.write_text(json.dumps(data), encoding="utf-8")
    return folder, packet


def raw(query, ids):
    return {
        "case_id": query.case_id,
        "query": query.query,
        "retrieved_doc_ids": ids,
        "scores": [0.1] * len(ids),
    }


class InfrastructureTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.candidate, self.packet = toy_candidate(self.root)

    def reviewed(self):
        output = self.root / "toy-reviewed"
        finalize_review(self.candidate, self.packet, output)
        return output

    def test_finalizer_pending_partial_hash_unknown_and_overwrite(self):
        original = json.loads(self.packet.read_text("utf-8"))
        for kind in ("pending", "partial", "hash", "unknown", "check", "missing_note"):
            with self.subTest(case_id=f"finalizer.{kind}"):
                data = json.loads(json.dumps(original))
                if kind == "pending":
                    for row in data["queries"]:
                        row["review_status"] = "pending"
                elif kind == "partial":
                    data["queries"][1]["review_status"] = "pending"
                elif kind == "hash":
                    data["corpus_sha256"] = "0" * 64
                elif kind == "unknown":
                    data["queries"][0]["relevant_doc_ids"] = ["unknown"]
                elif kind == "check":
                    data["queries"][0]["corpus_scope_checked"] = False
                else:
                    data["queries"][0]["reviewer_note"] = ""
                self.packet.write_text(json.dumps(data), encoding="utf-8")
                destination = self.root / f"refused-{kind}"
                with self.assertRaises(ValueError):
                    finalize_review(self.candidate, self.packet, destination)
                self.assertFalse(destination.exists())
        self.packet.write_text(json.dumps(original), encoding="utf-8")
        destination = self.reviewed()
        require_reviewed_dataset(destination, destination / "human_review.json")
        with self.assertRaises(FileExistsError):
            finalize_review(self.candidate, self.packet, destination)

    def test_math_rank1_rank3_multigold_no_match_empty_unanswerable(self):
        self.assertEqual(case_metrics(["a"], ["a"])["reciprocal_rank"], 1)
        metrics = case_metrics(["x", "y", "a", "b"], ["a", "b"])
        self.assertAlmostEqual(metrics["reciprocal_rank"], 1 / 3)
        self.assertEqual([metrics[f"recall_at_{k}"] for k in (1, 3, 5)], [0, 0.5, 1])
        self.assertEqual([metrics[f"hit_at_{k}"] for k in (1, 3, 5)], [False, True, True])
        for ids in ([], ["x", "y", "z", "u", "v", "a"]):
            metrics = case_metrics(ids, ["a"])
            self.assertEqual(metrics["reciprocal_rank"], 0)
            self.assertEqual(metrics["recall_at_5"], 0)
        rows = [
            {
                "answerable": answerable,
                "category": "toy",
                "difficulty": "easy",
                "query_type": "synonym",
                **case_metrics(["a"], ["a"] if answerable else []),
            }
            for answerable in (True, False)
        ]
        result = summarize(rows)
        for field in ("category", "difficulty", "query_type"):
            group = next(iter(result["groups"][field].values()))
            self.assertEqual(group["sample_count"], 2)
            self.assertEqual(group["answerable_count"], 1)
            self.assertEqual(group["unanswerable_excluded_count"], 1)
            self.assertEqual(group["metrics"]["reciprocal_rank"], 1)

    def test_gold_rank_diff_labels_ignore_similarity_scores(self):
        for before, after, expected in (
            (3, 1, "improved"),
            (1, 3, "regressed"),
            (2, 2, "unchanged"),
            (None, None, "both_failed"),
            (None, 3, "improved"),
            (1, None, "regressed"),
        ):
            self.assertEqual(rank_change(before, after), expected)
        _, _, queries = load_dataset(self.reviewed())
        left = [
            raw(queries[0], ["d3", "d4", "d0", "d1"]),
            raw(queries[1], ["d2"]),
            raw(queries[2], ["d3"]),
        ]
        right = [raw(queries[0], ["d0", "d1"]), raw(queries[1], ["d4"]), raw(queries[2], ["d4"])]
        result = formal_analysis(queries, left, right)
        self.assertEqual(
            [row["change"] for row in result["case_diffs"]],
            ["improved", "regressed", "not_applicable_unanswerable"],
        )
        self.assertEqual(result["unanswerable_count"], 1)
        self.assertEqual(result["semantic"]["overall"]["answerable_count"], 2)
        self.assertEqual(result["unanswerable_behavior"][0]["semantic"]["retrieved_top1"], ["d4"])
        self.assertIsNone(result["case_diffs"][2]["first_relevant_rank_after"])

    def test_raw_comparison_and_stability_are_not_quality_metrics(self):
        row = SimpleNamespace(case_id="unit", query="unit")
        suggestion = {
            "unit": {
                "suggested_answerable": True,
                "suggested_relevant_doc_ids": ["a"],
                "ambiguous": False,
                "warning": "unit",
            }
        }
        left, right = [raw(row, ["b", "c", "d", "e", "a"])], [raw(row, ["a", "f", "g", "h", "i"])]
        diff = raw_pair_diff(left, right, suggestion)[0]
        self.assertTrue(diff["flags"]["semantic_assisted_candidate_much_higher"])
        self.assertTrue(diff["flags"]["rankings_differ_strongly"])
        self.assertEqual(diff["top5_overlap_count"], 1)
        self.assertEqual(diff["candidate_annotation"], "candidate appears in semantic TopK")
        self.assertNotIn("recall", json.dumps(diff))
        self.assertNotIn("reciprocal_rank", json.dumps(diff))
        repeated = json.loads(json.dumps(left))
        repeated[0]["scores"][0] += 1e-8
        stable = stability(left, repeated)
        self.assertTrue(stable["rankings_identical"])
        self.assertTrue(stable["scores_within_tolerance"])
        self.assertFalse(stable["scores_exactly_identical"])
        suggestion["unit"]["suggested_relevant_doc_ids"] = []
        self.assertFalse(
            raw_pair_diff(left, right, suggestion)[0]["flags"][
                "neither_retrieves_assisted_candidates"
            ]
        )

    def test_live_review_consistency_audit_is_read_only(self):
        folder = ROOT / "eval/reviews/rag-dev-v1-review-v1"
        # The live review has since been human-finalized. Audit the saved pending
        # packet from that acceptance event, rather than resetting human Gold.
        acceptance = json.loads((folder / "HUMAN_ACCEPTANCE.json").read_text("utf-8"))
        historical_review = self.root / "pending-review.json"
        historical_review.write_text(json.dumps(acceptance["previous_review"]), encoding="utf-8")
        audit, suggestions = review_consistency(
            ROOT / "eval/datasets/rag-dev-v1",
            historical_review,
            folder / "CHECKLIST.md",
            folder / "ASSISTED_REVIEW.md",
        )
        self.assertEqual(audit["review_status_counts"], {"pending": 36})
        self.assertEqual(len(suggestions), 36)
        self.assertTrue(suggestions["rag-dev.q005"]["ambiguous"])

    def test_formal_pending_gold_refuses_before_model_or_destination(self):
        with patch.object(
            formal,
            "verified_model_runtime",
            side_effect=AssertionError("Model gate must not run before Gold"),
        ):
            with self.assertRaises(GoldReviewRequired):
                formal.formal_ab(
                    "refused",
                    ROOT / "eval/datasets/rag-dev-v1",
                    self.root,
                    self.root,
                    self.root,
                    output_root=self.root,
                )
        self.assertFalse((self.root / "refused").exists())

    def mocks(self):
        model = self.root / "unit-model"
        binding = {
            "model_path": str(model),
            "model_file_sha256": {"unit": "fixture"},
            "dimension": 8,
            "scope": "mocked temporary unit evidence only",
        }
        substitute = DeterministicTestEmbeddingProvider(dimension=8)
        # Only a test double: never used to execute current benchmark semantic retrieval.
        semantic = SimpleNamespace(
            provider_name="sentence_transformers",
            model_name=str(model),
            dimension=8,
            embed_documents=substitute.embed_documents,
            embed_query=substitute.embed_query,
        )
        return model, binding, semantic

    def test_formal_tiny_fixture_complete_pipeline_and_frozen_manifest(self):
        dataset = self.reviewed()
        model, binding, semantic = self.mocks()
        with (
            patch.object(formal, "verified_model_runtime", return_value=binding),
            patch.object(
                formal,
                "model_identity",
                return_value={key: binding[key] for key in ("model_path", "model_file_sha256")},
            ),
            patch.object(formal, "experiment_environment", return_value={"scope": "unit only"}),
            patch.object(formal, "SentenceTransformersEmbeddingProvider", return_value=semantic),
        ):
            folder = formal.formal_ab(
                "unit-ab", dataset, model, self.root, self.root, output_root=self.root
            )
        self.assertEqual(verify(folder)["status"], "completed")
        self.assertEqual(
            json.loads((folder / "deterministic_retrieval_manifest.json").read_text("utf-8"))[
                "status"
            ],
            "raw_completed",
        )
        result = json.loads((folder / "comparison.json").read_text("utf-8"))
        self.assertEqual(result["unanswerable_count"], 1)
        self.assertEqual(result["deterministic"]["overall"]["sample_count"], 3)
        experiment = json.loads((folder / "experiment.json").read_text("utf-8"))
        self.assertEqual(experiment["dataset_identity"]["review_status"], "fully_reviewed")
        self.assertFalse(experiment["experiment_controls"]["reranker"])
        self.assertEqual(experiment["review_sha256"], sha256(dataset / "reviews.json"))

    def test_formal_second_run_failure_never_releases_partial_metrics(self):
        dataset = self.reviewed()
        model, binding, semantic = self.mocks()

        def fail_second(label, *args, **kwargs):
            if label == "semantic":
                raise RuntimeError("Unit-only dependent failure")
            return run_retrieval(label, *args, **kwargs)

        with (
            patch.object(formal, "verified_model_runtime", return_value=binding),
            patch.object(formal, "experiment_environment", return_value={"scope": "unit only"}),
            patch.object(formal, "SentenceTransformersEmbeddingProvider", return_value=semantic),
            patch.object(formal, "run_retrieval", side_effect=fail_second),
            patch.object(
                formal, "formal_analysis", side_effect=AssertionError("No partial metrics allowed")
            ),
        ):
            with self.assertRaises(RuntimeError):
                formal.formal_ab(
                    "unit-failure", dataset, model, self.root, self.root, output_root=self.root
                )
        folder = self.root / "unit-failure"
        self.assertEqual(verify(folder)["status"], "failed")
        self.assertIsNone(
            json.loads((folder / "result.json").read_text("utf-8"))["model_quality_metrics"]
        )
        self.assertFalse((folder / "comparison.json").exists())

    def test_formal_runtime_failure_refuses_before_raw_execution(self):
        dataset = self.reviewed()
        with (
            patch.object(
                formal, "verified_model_runtime", side_effect=ValueError("Unit blocked runtime")
            ),
            patch.object(formal, "run_retrieval", side_effect=AssertionError("Should not execute")),
        ):
            with self.assertRaises(ValueError):
                formal.formal_ab(
                    "unit-blocked", dataset, self.root, self.root, self.root, output_root=self.root
                )
        self.assertFalse((self.root / "unit-blocked").exists())

    def test_model_byte_change_rejected_by_eval_binding(self):
        # Temporary simulated smoke receipt tests checksum boundary, not model execution.
        model = self.root / "local-toy-model"
        model.mkdir()
        for name in (
            "config.json",
            "modules.json",
            "config_sentence_transformers.json",
            "tokenizer.json",
            "pytorch_model.bin",
        ):
            (model / name).write_bytes(b"temporary unit fixture, not real model")
        identity = model_identity(model)
        evidence = reserve("unit-evidence", self.root)
        (evidence / "before.json").write_text(
            json.dumps({"model_files": identity["model_file_sha256"]}), encoding="utf-8"
        )
        (evidence / "result.json").write_text(
            json.dumps(
                {
                    "runtime_status": "operational",
                    "model_path": str(model),
                    "provider": {"dimension": 8},
                }
            ),
            encoding="utf-8",
        )
        seal(
            evidence,
            {
                "schema": "local_semantic_validation_v1",
                "production_identity": production_identity(),
            },
        )
        (model / "pytorch_model.bin").write_bytes(b"changed unit weights")
        with self.assertRaisesRegex(ValueError, "bytes differ"):
            verified_model_runtime(model, self.root, evidence)


if __name__ == "__main__":
    unittest.main()
