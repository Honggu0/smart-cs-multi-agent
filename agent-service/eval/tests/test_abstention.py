"""Calibration isolation and gate/quality accounting on independent toy data."""

import copy
import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

from eval.retrieval.abstention import (
    SIGNALS,
    calibrate,
    decision,
    gate_metrics,
    load_split,
    prepare_split,
    quality,
    signal_values,
    split_ids,
    subtype,
)
from eval.run import ROOT


def row(case_id, answerable, value, rank=None):
    return {
        "case_id": case_id,
        "answerable": answerable,
        "signals": {k: value for k in SIGNALS},
        "difficulty": "hard",
        "category": "toy",
        "query_type": "hard_negative",
        "ranking": {
            "recall_at_1": int(rank == 1),
            "recall_at_3": int(rank is not None),
            "mrr_at_3": 1 / rank if rank else 0,
        },
    }


class AbstentionTests(unittest.TestCase):
    def test_live_business_annotation_takes_priority_over_original_category(self):
        q = SimpleNamespace(case_id="rag-dev.q035", category="out_of_scope")
        self.assertEqual(subtype(q), "requires-live-business-data")

    def test_split_deterministic_disjoint_stratified_and_order_independent(self):
        queries = [SimpleNamespace(case_id=f"positive-{i}", answerable=True) for i in range(28)]
        queries += [SimpleNamespace(case_id=f"negative-{i}", answerable=False) for i in range(8)]
        ids = split_ids(queries)
        self.assertEqual(ids, split_ids(list(reversed(queries))))
        self.assertFalse(set(ids["calibration"]) & set(ids["evaluation"]))
        for values in ids.values():
            self.assertEqual(sum(i.startswith("positive") for i in values), 14)
            self.assertEqual(sum(i.startswith("negative") for i in values), 4)
        self.assertEqual(set(ids["calibration"] + ids["evaluation"]), {q.case_id for q in queries})

    def test_split_freeze_no_overwrite_and_tamper_refusal(self):
        dataset = ROOT / "eval/datasets/rag-dev-v1-reviewed"
        with TemporaryDirectory() as temporary:
            folder = Path(temporary) / "toy-split"
            prepare_split(dataset, folder)
            load_split(dataset, folder)
            with self.assertRaises(FileExistsError):
                prepare_split(dataset, folder)
            ids = json.loads((folder / "split.json").read_text("utf-8"))
            ids["evaluation"][0] = ids["calibration"][0]
            (folder / "split.json").write_text(json.dumps(ids), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_split(dataset, folder)

    def test_signals_use_original_score_of_reranked_top1(self):
        prediction = {"retrieved_doc_ids": list("abcde"), "scores": [0.8, 0.6, 0.5, 0.4, 0.3]}
        signals = signal_values(prediction, ["c", "a", "b"])
        self.assertEqual(signals["top1_score"], 0.8)
        self.assertAlmostEqual(signals["top1_top2_margin"], 0.2)
        self.assertEqual(signals["reranked_top1_original_similarity"], 0.5)
        for change in (
            {"scores": [float("nan"), 0.6, 0.5, 0.4, 0.3]},
            {"scores": [0.3, 0.6, 0.5, 0.4, 0.3]},
        ):
            with self.assertRaises(ValueError):
                signal_values({**prediction, **change}, ["a"])
        with self.assertRaises(ValueError):
            signal_values(prediction, ["outside"])

    def test_confusion_metrics_and_threshold_equality(self):
        rows = [
            row("p1", True, 0.8),
            row("p2", True, 0.4),
            row("n1", False, 0.9),
            row("n2", False, 0.2),
        ]
        result = gate_metrics(rows, "top1_score", 0.4)
        self.assertEqual(result["false_abstention_count"], 0)
        self.assertEqual(result["false_accept_count"], 1)
        self.assertEqual(result["balanced_accuracy"], 0.75)
        result = gate_metrics(rows, "top1_score", 0.5)
        self.assertEqual(result["false_abstention_rate"], 0.5)
        self.assertEqual(result["false_acceptance_rate"], 0.5)

    def test_sweep_includes_accept_all_and_reject_all_and_feasible_choice(self):
        rows = [row("p", True, 0.6), row("n", False, 0.4)]
        sweep, selected, per_signal = calibrate(rows)
        self.assertTrue(
            any(r["false_accept_count"] == 1 and r["false_abstention_count"] == 0 for r in sweep)
        )
        self.assertTrue(
            any(r["false_accept_count"] == 0 and r["false_abstention_count"] == 1 for r in sweep)
        )
        self.assertEqual(selected["signal"], "top1_score")
        self.assertEqual(selected["threshold"], 0.6)
        self.assertEqual(selected["unanswerable_reject_rate"], 1)
        self.assertEqual(set(per_signal), set(SIGNALS))

    def test_heldout_poison_cannot_change_calibration_choice(self):
        calibration = [row("cal-p", True, 0.6), row("cal-n", False, 0.4)]
        before = copy.deepcopy(calibration)
        _, chosen, _ = calibrate(calibration)
        for heldout in (
            [row("eval-p", True, 0.1), row("eval-n", False, 0.99)],
            [row("eval-p", True, 0.99), row("eval-n", False, 0.01)],
        ):
            gate_metrics(heldout, chosen["signal"], chosen["threshold"])
            self.assertEqual(calibrate(calibration)[1], chosen)
        self.assertEqual(calibration, before)

    def test_accepted_quality_does_not_hide_rejected_positives(self):
        rows = [row("easy", True, 0.8, 1), row("hard", True, 0.3, None), row("none", False, 0.1)]
        result = quality(rows, "top1_score", 0.5)
        self.assertEqual(result["accepted_only"]["mrr_at_3"], 1)
        self.assertEqual(result["before_gate"]["mrr_at_3"], 0.5)
        self.assertEqual(result["coverage_weighted_zero_for_abstentions"]["mrr_at_3"], 0.5)
        self.assertEqual(result["accepted_answerable_count"], 1)
        self.assertEqual(result["rejected_answerable_count"], 1)

    def test_similarity_overlap_may_force_accept_all(self):
        rows = [row("p", True, 0.4), row("hard-negative", False, 0.8)]
        _, chosen, _ = calibrate(rows)
        self.assertEqual(chosen["false_abstention_count"], 0)
        self.assertEqual(chosen["unanswerable_reject_rate"], 0)

    def test_empty_denominators_and_decision(self):
        metrics = gate_metrics([], "top1_score", 0.5)
        self.assertIsNone(metrics["balanced_accuracy"])
        self.assertEqual(decision(metrics), "inconclusive")
        self.assertEqual(
            decision({"false_abstention_rate": 0, "unanswerable_reject_rate": 0.75}),
            "simple_threshold_promising",
        )
        self.assertEqual(
            decision({"false_abstention_rate": 0.1, "unanswerable_reject_rate": 1}),
            "simple_threshold_insufficient",
        )


if __name__ == "__main__":
    unittest.main()
