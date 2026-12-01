"""Offline development calibration/evaluation of scalar retrieval abstention gates."""

import argparse
import hashlib
import json
import math

from eval.retrieval.dataset import load_dataset, require_reviewed_dataset
from eval.retrieval.prompt_ab import V1_SYSTEM
from eval.retrieval.reranker_ab import load_inputs, ranking_metrics
from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, harness_identity, now, production_identity, sha256, write_json
from eval.safety import offline_execution

SEED = "phase15-abstention-v1"
SIGNALS = ("top1_score", "top1_top2_margin", "reranked_top1_original_similarity")
FALSE_ABSTENTION_LIMIT = 0.05
REJECTION_TARGET = 0.75


def split_ids(queries, seed=SEED):
    groups = {}
    for label in (True, False):
        ordered = sorted(
            (q.case_id for q in queries if q.answerable is label),
            key=lambda case_id: hashlib.sha256(f"{seed}|{label}|{case_id}".encode()).hexdigest(),
        )
        if len(ordered) < 2:
            raise ValueError("Each answerability stratum needs calibration and evaluation cases")
        half = len(ordered) // 2
        groups[label] = (ordered[:half], ordered[half:])
    return {
        "calibration": sorted(groups[True][0] + groups[False][0]),
        "evaluation": sorted(groups[True][1] + groups[False][1]),
    }


def prepare_split(dataset, destination):
    require_reviewed_dataset(dataset, dataset / "human_review.json")
    manifest, _, queries = load_dataset(dataset)
    ids = split_ids(queries)
    destination.mkdir(parents=True, exist_ok=False)
    write_json(destination / "split.json", ids)
    write_json(
        destination / "manifest.json",
        {
            "created_at": now(),
            "seed": SEED,
            "algorithm": "SHA256(seed|answerable|case_id) ascending per stratum; first floor(n/2) calibration",
            "dataset_identity": manifest.model_dump(),
            "split_sha256": sha256(destination / "split.json"),
            "stratification": "answerable only; no scores, predictions, categories or outcomes used",
            "selection_policy": "Calibrate only. False abstention <= 0.05; maximize rejection; prefer fewer false abstentions; ties use signal declaration order then lowest threshold.",
            "signals": list(SIGNALS),
            "primary_reranker_repetition": 1,
            "evaluation_targets": {
                "false_abstention_rate_max": FALSE_ABSTENTION_LIMIT,
                "unanswerable_rejection_rate_min": REJECTION_TARGET,
            },
        },
    )


def load_split(dataset, folder):
    manifest, _, queries = load_dataset(dataset)
    packet = json.loads((folder / "manifest.json").read_text("utf-8"))
    ids = json.loads((folder / "split.json").read_text("utf-8"))
    if (
        packet["dataset_identity"] != manifest.model_dump()
        or packet["split_sha256"] != sha256(folder / "split.json")
        or packet["seed"] != SEED
        or ids != split_ids(queries)
        or packet["signals"] != list(SIGNALS)
        or packet["primary_reranker_repetition"] != 1
    ):
        raise ValueError("Frozen split identity/algorithm mismatch")
    return packet, ids


def signal_values(prediction, reranked_ids):
    ids, scores = prediction["retrieved_doc_ids"], prediction["scores"]
    if (
        len(ids) != 5
        or len(set(ids)) != 5
        or len(scores) != 5
        or not all(
            type(s) in (int, float) and math.isfinite(s) and -1.00001 <= s <= 1.00001
            for s in scores
        )
        or any(a < b - 1e-7 for a, b in zip(scores, scores[1:]))
        or not reranked_ids
        or len(reranked_ids) > 3
        or len(set(reranked_ids)) != len(reranked_ids)
        or not set(reranked_ids) <= set(ids)
    ):
        raise ValueError("Invalid normalized-IP candidate/score inventory")
    return {
        "top1_score": scores[0],
        "top1_top2_margin": scores[0] - scores[1],
        "reranked_top1_original_similarity": scores[ids.index(reranked_ids[0])],
    }


def gate_metrics(rows, signal, threshold):
    if not math.isfinite(threshold) or signal not in SIGNALS:
        raise ValueError("Finite threshold and supported signal required")
    positives = [r for r in rows if r["answerable"]]
    negatives = [r for r in rows if not r["answerable"]]
    fa = sum(r["signals"][signal] < threshold for r in positives)
    fp = sum(r["signals"][signal] >= threshold for r in negatives)
    aar = (len(positives) - fa) / len(positives) if positives else None
    urr = (len(negatives) - fp) / len(negatives) if negatives else None
    return {
        "sample_count": len(rows),
        "answerable_count": len(positives),
        "unanswerable_count": len(negatives),
        "answerable_accept_rate": aar,
        "unanswerable_reject_rate": urr,
        "false_abstention_count": fa,
        "false_accept_count": fp,
        "false_abstention_rate": fa / len(positives) if positives else None,
        "false_acceptance_rate": fp / len(negatives) if negatives else None,
        "balanced_accuracy": (aar + urr) / 2 if aar is not None and urr is not None else None,
    }


def calibrate(rows):
    """Takes ONLY calibration rows. No evaluation records or metrics accepted here."""
    if (
        not rows
        or not any(r["answerable"] for r in rows)
        or not any(not r["answerable"] for r in rows)
    ):
        raise ValueError("Calibration needs both classes")
    sweeps = []
    for signal in SIGNALS:
        values = sorted({r["signals"][signal] for r in rows})
        thresholds = [
            math.nextafter(values[0], -math.inf),
            *values,
            math.nextafter(values[-1], math.inf),
        ]
        for threshold in thresholds:
            metrics = gate_metrics(rows, signal, threshold)
            sweeps.append(
                {
                    "signal": signal,
                    "threshold": threshold,
                    **metrics,
                    "feasible": metrics["false_abstention_rate"] <= FALSE_ABSTENTION_LIMIT,
                }
            )
    feasible = [row for row in sweeps if row["feasible"]]
    selected = min(
        feasible,
        key=lambda r: (
            -r["unanswerable_reject_rate"],
            r["false_abstention_count"],
            SIGNALS.index(r["signal"]),
            r["threshold"],
        ),
    )
    per_signal = {
        signal: min(
            (r for r in feasible if r["signal"] == signal),
            key=lambda r: (
                -r["unanswerable_reject_rate"],
                r["false_abstention_count"],
                r["threshold"],
            ),
        )
        for signal in SIGNALS
    }
    return sweeps, selected, per_signal


def subtype(query):
    """Diagnostic annotation from query wording, never an input to signal/calibration."""
    if query.case_id in {"rag-dev.q021", "rag-dev.q026", "rag-dev.q035"}:
        return "requires-live-business-data"
    if query.category == "out_of_scope":
        return "out-of-scope"
    return "policy-gap"


def quality(rows, signal, threshold):
    positive = [r for r in rows if r["answerable"]]
    accepted = [r for r in positive if r["signals"][signal] >= threshold]
    rejected = [r for r in positive if r["signals"][signal] < threshold]
    keys = ("recall_at_1", "recall_at_3", "mrr_at_3")

    def aggregate(items):
        return {
            k: sum(r["ranking"][k] for r in items) / len(items) if items else None for k in keys
        }

    groups = {}
    for field in ("difficulty", "category", "query_type"):
        groups[field] = {}
        for value in sorted({r[field] for r in positive}):
            all_group = [r for r in positive if r[field] == value]
            kept = [r for r in accepted if r[field] == value]
            groups[field][value] = {
                "answerable_count": len(all_group),
                "accepted_count": len(kept),
                "accept_rate": len(kept) / len(all_group),
                "accepted_quality": aggregate(kept),
            }
    return {
        "all_answerable_count": len(positive),
        "accepted_answerable_count": len(accepted),
        "rejected_answerable_count": len(rejected),
        "before_gate": aggregate(positive),
        "accepted_only": aggregate(accepted),
        "rejected_only": aggregate(rejected),
        "coverage_weighted_zero_for_abstentions": {
            k: sum(r["ranking"][k] for r in accepted) / len(positive) if positive else None
            for k in keys
        },
        "acceptance_by_slice": groups,
    }


def observations(queries, raw, reranker_rows, repetition):
    indexed = {r["case_id"]: r for r in reranker_rows if r["repetition"] == repetition}
    result = []
    for query in queries:
        ids = indexed[query.case_id]["final_doc_ids"]
        result.append(
            {
                "case_id": query.case_id,
                "query": query.query,
                "answerable": query.answerable,
                "difficulty": query.difficulty,
                "category": query.category,
                "query_type": query.query_type,
                "unanswerable_type": subtype(query) if not query.answerable else None,
                "signals": signal_values(raw[query.case_id], ids),
                "reranked_top3": ids,
                "ranking": ranking_metrics(ids, query.relevant_doc_ids),
            }
        )
    return result


def decision(metrics):
    if metrics["false_abstention_rate"] is None or metrics["unanswerable_reject_rate"] is None:
        return "inconclusive"
    if (
        metrics["false_abstention_rate"] <= FALSE_ABSTENTION_LIMIT
        and metrics["unanswerable_reject_rate"] >= REJECTION_TARGET
    ):
        return "simple_threshold_promising"
    return "simple_threshold_insufficient"


def report(result):
    lines = [
        "# Phase 15 — Retrieval Abstention Gate Evaluation",
        "",
        f"Decision: **{result['decision']}**",
        "",
        "Development held-out split, not a blind independent benchmark. No production changes or new model calls.",
        "",
        "## Selected calibration-only gate",
        "",
        "```json",
        json.dumps(result["selected"], indent=2),
        "```",
        "",
        "## Held-out evaluation",
        "",
        "```json",
        json.dumps(result["held_out"], indent=2),
        "```",
        "",
        "## Complete calibration sweep",
        "",
        "| Signal | Threshold | Answerable accept | Unanswerable reject | False abstention | False accept | Feasible |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in result["calibration_sweep"]:
        lines.append(
            f"| {r['signal']} | {r['threshold']} | {r['answerable_accept_rate']} | {r['unanswerable_reject_rate']} | {r['false_abstention_count']} | {r['false_accept_count']} | {r['feasible']} |"
        )
    for field in (
        "evaluation_quality",
        "false_abstentions",
        "false_acceptances",
        "focus_cases",
        "unanswerable_types",
        "repeat_sensitivity",
    ):
        lines += [
            "",
            f"## {field}",
            "",
            "```json",
            json.dumps(result[field], ensure_ascii=False, indent=2),
            "```",
        ]
    lines += [
        "",
        "## Limitations",
        "",
        "Only 14 answerable / 4 unanswerable evaluation examples; one negative changes rates by 25 percentage points.",
        "Queries/corpus were already inspected in prior phases; split is a fixed development holdout, not blind external validation.",
        "Near-duplicate topics may cross the answerability-stratified split. Scalar similarities are not calibrated answerability probabilities.",
        "Accepted-only quality must be read with coverage and zero-for-abstentions quality. No classifier, extra LLM, generation or threshold deployment.",
        "Unanswerable subtype annotations are diagnostic only and do not modify human Gold or threshold selection.",
    ]
    return "\n".join(lines) + "\n"


def run(run_id, dataset, split_folder, baseline, reranker_folder, output_root):
    manifest, _, queries, raw, _ = load_inputs(dataset, baseline)
    split_manifest, ids = load_split(dataset, split_folder)
    reranker_manifest = verify(reranker_folder)
    if (
        reranker_manifest["schema"] != "reranker_ab_v1"
        or reranker_manifest["status"] != "completed"
        or reranker_manifest["production_identity"] != production_identity()
    ):
        raise ValueError("Frozen production reranker run required")
    experiment = json.loads((reranker_folder / "experiment.json").read_text("utf-8"))
    if experiment["dataset_identity"] != manifest.model_dump() or experiment[
        "baseline_manifest_sha256"
    ] != sha256(baseline / "retrieval_manifest.json"):
        raise ValueError("Reranker uses a different dataset or BGE candidate space")
    rows = [
        json.loads(line)
        for line in (reranker_folder / "raw_records.jsonl").read_text("utf-8").splitlines()
    ]
    expected = {(i, q.case_id) for i in (1, 2, 3) for q in queries}
    keys = [(r["repetition"], r["case_id"]) for r in rows]
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise ValueError("Complete unique three-repetition reranker inventory required")
    for r in rows:
        if (
            r["status"] != "success"
            or r["candidate_doc_ids"] != raw[r["case_id"]]["retrieved_doc_ids"]
            or r["messages"][0]["content"] != V1_SYSTEM
        ):
            raise ValueError("Reranker prompt/candidates/status mismatch")
    primary = observations(queries, raw, rows, 1)
    calibration = [r for r in primary if r["case_id"] in ids["calibration"]]
    sweep, selected, per_signal = calibrate(calibration)
    # Selection is now fixed. Only below this line are held-out signals scored.
    evaluation = [r for r in primary if r["case_id"] in ids["evaluation"]]
    signal, threshold = selected["signal"], selected["threshold"]
    metrics = gate_metrics(evaluation, signal, threshold)
    classified = [
        {
            **r,
            "split": "calibration" if r["case_id"] in ids["calibration"] else "evaluation",
            "gate_accepted": r["signals"][signal] >= threshold,
        }
        for r in primary
    ]
    by_type = {}
    for label in sorted({r["unanswerable_type"] for r in evaluation if not r["answerable"]}):
        items = [
            r for r in classified if r["split"] == "evaluation" and r["unanswerable_type"] == label
        ]
        by_type[label] = {
            "count": len(items),
            "rejected_count": sum(not r["gate_accepted"] for r in items),
            "case_ids": [r["case_id"] for r in items],
        }
    result = {
        "selected": selected,
        "per_signal_calibration_choices": per_signal,
        "calibration_sweep": sweep,
        "held_out": metrics,
        "evaluation_quality": quality(evaluation, signal, threshold),
        "false_abstentions": [
            r
            for r in classified
            if r["split"] == "evaluation" and r["answerable"] and not r["gate_accepted"]
        ],
        "false_acceptances": [
            r
            for r in classified
            if r["split"] == "evaluation" and not r["answerable"] and r["gate_accepted"]
        ],
        "focus_cases": [
            r
            for r in classified
            if r["case_id"] in {"rag-dev.q005", "rag-dev.q034", "rag-dev.q035", "rag-dev.q036"}
        ],
        "unanswerable_types": by_type,
        "repeat_sensitivity": [],
        "decision": decision(metrics),
    }
    for repetition in (1, 2, 3):
        obs = observations(queries, raw, rows, repetition)
        heldout = [r for r in obs if r["case_id"] in ids["evaluation"]]
        result["repeat_sensitivity"].append(
            {
                "repetition": repetition,
                "fixed_threshold": threshold,
                "held_out": gate_metrics(heldout, signal, threshold),
                "quality": quality(heldout, signal, threshold),
            }
        )
    folder = reserve(run_id, output_root)
    write_json(
        folder / "experiment.json",
        {
            "created_at": now(),
            "production_identity": production_identity(),
            "harness_identity": harness_identity(),
            "dataset_identity": manifest.model_dump(),
            "split_manifest": split_manifest,
            "split_manifest_sha256": sha256(split_folder / "manifest.json"),
            "baseline_manifest_sha256": sha256(baseline / "retrieval_manifest.json"),
            "reranker_manifest_sha256": sha256(reranker_folder / "retrieval_manifest.json"),
            "signals": list(SIGNALS),
            "primary_repetition": 1,
            "new_llm_calls": 0,
            "new_embedding_calls": 0,
            "new_retrieval_calls": 0,
            "acceptance_rule": "signal >= threshold",
            "threshold_selection_data": ids["calibration"],
            "decision_targets": {
                "false_abstention_max": FALSE_ABSTENTION_LIMIT,
                "unanswerable_rejection_min": REJECTION_TARGET,
            },
        },
    )
    write_json(folder / "split.json", ids)
    write_json(folder / "observations.json", classified)
    write_json(folder / "threshold_sweep.json", sweep)
    write_json(folder / "selected_threshold.json", selected)
    write_json(folder / "result.json", result)
    (folder / "report.md").write_text(report(result), encoding="utf-8")
    seal(
        folder,
        {
            "schema": "retrieval_abstention_v1",
            "run_id": run_id,
            "created_at": now(),
            "status": "completed",
            "production_identity": production_identity(),
        },
    )
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-split", action="store_true")
    parser.add_argument("--run-id")
    args = parser.parse_args()
    dataset = ROOT / "eval/datasets/rag-dev-v1-reviewed"
    split_folder = ROOT / "eval/splits/abstention-dev-v1"
    with offline_execution():
        if args.prepare_split:
            prepare_split(dataset, split_folder)
            print(f"Frozen split: {split_folder}")
        else:
            if not args.run_id:
                parser.error("--run-id required")
            folder = run(
                args.run_id,
                dataset,
                split_folder,
                ROOT / "eval/runs/rag-reviewed-ab-v1",
                ROOT / "eval/runs/reranker-ab-v2",
                ROOT / "eval/runs",
            )
            print(f"Abstention report: {folder / 'report.md'}")


if __name__ == "__main__":
    main()
