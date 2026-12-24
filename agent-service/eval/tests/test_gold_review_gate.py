"""Temporary simulated human decisions test contracts only; never approve live Gold."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from eval.retrieval.dataset import (
    GoldReviewRequired,
    load_dataset,
    require_human_review,
    require_reviewed_dataset,
)
from eval.retrieval.review import finalize_review, prepare_review
from eval.retrieval.run import require_operational_runtime, run_retrieval
from eval.run import ROOT, sha256
from memory.embeddings import DeterministicTestEmbeddingProvider

DATASET = ROOT / "eval/datasets/rag-dev-v1"


class GoldReviewGateTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        prepare_review(DATASET, self.root / "review")
        self.packet_path = self.root / "review/review.json"

    def simulated_packet(self):
        # These values exist only inside a temporary unittest fixture, not in user data.
        packet = json.loads(self.packet_path.read_text("utf-8"))
        packet.update(
            reviewer_identifier="unit-test-reviewer",
            review_timestamp="2026-10-08T00:00:00+00:00",
            corpus_reviewed=True,
        )
        for row in packet["queries"]:
            row.update(
                review_status="reviewed",
                reviewer_note="Simulated unit-test decision, not an actual human Gold review.",
            )
            for key in [
                "answerability_checked",
                "relevance_completeness_checked",
                "hard_negatives_checked",
                "corpus_scope_checked",
                "classification_checked",
            ]:
                row[key] = True
        return packet

    def save_packet(self, packet):
        self.packet_path.write_text(json.dumps(packet, ensure_ascii=False), encoding="utf-8")

    def test_review_packet_is_pending_and_q005_focused_without_gold_changes(self):
        packet = json.loads(self.packet_path.read_text("utf-8"))
        _, _, queries = load_dataset(DATASET)
        self.assertEqual(len(packet["queries"]), 36)
        for original, row in zip(queries, packet["queries"]):
            self.assertEqual(row["review_status"], "pending")
            self.assertEqual(row["relevant_doc_ids"], original.relevant_doc_ids)
            self.assertEqual(row["answerable"], original.answerable)
            self.assertEqual(row["reviewer_note"], "")
        focus = next(row for row in packet["queries"] if row["case_id"] == "rag-dev.q005")
        self.assertIn("人工审核重点", focus["focus_note"])

    def test_review_summary_receipt_cannot_bypass_candidate_manifest(self):
        manifest, _, _ = load_dataset(DATASET)
        path = self.root / "summary.json"
        path.write_text(
            json.dumps(
                {
                    "reviewer_type": "human",
                    "reviewer": "unit-test-reviewer",
                    "status": "approved",
                    "reviewed_at": "2026-10-08",
                    "dataset_version": manifest.dataset_version,
                    "corpus_sha256": manifest.corpus_sha256,
                    "queries_sha256": manifest.queries_sha256,
                }
            ),
            encoding="utf-8",
        )
        with self.assertRaises(GoldReviewRequired):
            require_human_review(manifest, path)
        with patch.object(
            DeterministicTestEmbeddingProvider,
            "embed_documents",
            side_effect=AssertionError("Scoring gate must precede embedding"),
        ):
            with self.assertRaises(GoldReviewRequired):
                run_retrieval(
                    "refused",
                    DATASET,
                    DeterministicTestEmbeddingProvider(),
                    score=True,
                    review=path,
                    output_root=self.root,
                )
        self.assertFalse((self.root / "refused").exists())

    def test_review_pending_rejected_and_missing_rows_refuse_freeze(self):
        for state in ["pending", "rejected", "missing", "duplicate"]:
            with self.subTest(case_id=f"review.incomplete.{state}"):
                packet = self.simulated_packet()
                if state == "missing":
                    packet["queries"].pop()
                elif state == "duplicate":
                    packet["queries"].append(packet["queries"][0])
                else:
                    packet["queries"][4]["review_status"] = state
                self.save_packet(packet)
                with self.assertRaises(ValueError):
                    finalize_review(DATASET, self.packet_path, self.root / f"refused-{state}")
                self.assertFalse((self.root / f"refused-{state}").exists())

    def test_review_checklist_false_note_blank_and_unknown_gold_refuse_freeze(self):
        for kind in ["check", "note", "unknown", "hash", "timestamp", "personal_identifier"]:
            with self.subTest(case_id=f"review.invalid.{kind}"):
                packet = self.simulated_packet()
                if kind == "check":
                    packet["queries"][0]["hard_negatives_checked"] = False
                elif kind == "note":
                    packet["queries"][0]["reviewer_note"] = " "
                elif kind == "unknown":
                    packet["queries"][0]["relevant_doc_ids"] = ["absent"]
                elif kind == "hash":
                    packet["queries_sha256"] = "wrong"
                elif kind == "timestamp":
                    packet["review_timestamp"] = "2026-10-08"
                else:
                    packet["reviewer_identifier"] = "somebody@example.com"
                self.save_packet(packet)
                with self.assertRaises(ValueError):
                    finalize_review(DATASET, self.packet_path, self.root / f"refused-{kind}")

    def test_review_freeze_uses_only_explicit_human_fields_and_is_immutable(self):
        packet = self.simulated_packet()
        packet["queries"][4].update(
            query="Unit-test explicit edited query?", answerable=False, relevant_doc_ids=[]
        )
        self.save_packet(packet)
        output = self.root / "reviewed-toy-unit-test"
        finalize_review(DATASET, self.packet_path, output)
        manifest, _, queries = load_dataset(output)
        self.assertEqual(manifest.review_status, "fully_reviewed")
        self.assertEqual(queries[4].query, "Unit-test explicit edited query?")
        self.assertEqual(queries[4].relevant_doc_ids, [])
        require_reviewed_dataset(output, output / "human_review.json")
        with self.assertRaises(FileExistsError):
            finalize_review(DATASET, self.packet_path, output)
        with self.assertRaises(ValueError):
            run_retrieval(
                "blocked-runtime",
                output,
                DeterministicTestEmbeddingProvider(),
                score=True,
                review=output / "human_review.json",
                output_root=self.root,
            )
        self.assertFalse((self.root / "blocked-runtime").exists())

    def test_review_record_mutation_and_pending_rows_block_scoring(self):
        self.save_packet(self.simulated_packet())
        output = self.root / "reviewed-toy-unit-test"
        finalize_review(DATASET, self.packet_path, output)
        with (output / "reviews.json").open("a", encoding="utf-8") as stream:
            stream.write("\n")
        with self.assertRaises(GoldReviewRequired):
            require_reviewed_dataset(output, output / "human_review.json")

    def test_review_pending_query_blocks_even_with_updated_matching_hashes(self):
        self.save_packet(self.simulated_packet())
        output = self.root / "reviewed-toy-unit-test"
        finalize_review(DATASET, self.packet_path, output)
        path = output / "queries.jsonl"
        rows = [json.loads(line) for line in path.read_text("utf-8").splitlines()]
        rows[0]["review_status"] = "pending"
        path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")
        for name in ("manifest.json", "human_review.json"):
            metadata = json.loads((output / name).read_text("utf-8"))
            metadata["queries_sha256"] = sha256(path)
            (output / name).write_text(json.dumps(metadata), encoding="utf-8")
        with self.assertRaises(GoldReviewRequired):
            require_reviewed_dataset(output, output / "human_review.json")

    def test_review_runtime_blocked_evidence_cannot_qualify(self):
        with self.assertRaises(ValueError):
            require_operational_runtime(
                ROOT / "eval/runs/semantic-runtime-smoke-attempt-v1",
                DeterministicTestEmbeddingProvider(),
            )


if __name__ == "__main__":
    unittest.main()
