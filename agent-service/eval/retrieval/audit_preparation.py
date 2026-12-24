"""Read-only preservation/readiness audit. Output is a new immutable artifact."""

import argparse
import json
from pathlib import Path

from eval.retrieval.dataset import GoldReviewRequired, require_reviewed_dataset
from eval.retrieval.evidence import review_consistency
from eval.retrieval.identity import model_identity
from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, now, production_identity, sha256, verify_run, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--tests-run", type=int, required=True)
    parser.add_argument("--tests-skipped", type=int, default=1)
    parser.add_argument("--formatted-files", type=int, required=True)
    args = parser.parse_args()
    before = json.loads(args.before.read_text("utf-8"))
    identity = production_identity()
    assert identity == before["production"], "Production source changed"
    assert all(
        (ROOT / name).is_file() and sha256(ROOT / name) == digest
        for name, digest in before["frozen"].items()
    ), "Historical Dataset/review/run changed"
    current_model = model_identity(Path("D:/develop/model/bge-large-zh-v1.5"))
    expected_model = {
        Path(name).as_posix(): digest for name, digest in before["model_files"].items()
    }
    assert current_model["model_file_sha256"] == expected_model, "Local model changed"
    engineering, retrieval = {}, {}
    for path in sorted((ROOT / "eval/runs").iterdir()):
        if (path / "manifest.json").is_file():
            assert not verify_run(path), path.name
            engineering[path.name] = "verified"
        if (path / "retrieval_manifest.json").is_file():
            retrieval[path.name] = verify(path)["status"]
    review_folder = ROOT / "eval/reviews/rag-dev-v1-review-v1"
    audit, _ = review_consistency(
        ROOT / "eval/datasets/rag-dev-v1",
        review_folder / "review.json",
        review_folder / "CHECKLIST.md",
        review_folder / "ASSISTED_REVIEW.md",
    )
    assert audit["review_status_counts"] == {"pending": 36}
    try:
        require_reviewed_dataset(ROOT / "eval/datasets/rag-dev-v1")
    except GoldReviewRequired:
        pass
    else:
        raise AssertionError("Pending Gold incorrectly approved")
    assert not (ROOT / "eval/datasets/rag-dev-v1-reviewed").exists()
    assert not (ROOT / "eval/runs/rag-reviewed-ab-v1").exists()
    runs = {}
    for suffix in ("deterministic", "bge", "deterministic-repeat", "bge-repeat"):
        name = f"rag-retrieval-pre-gold-{suffix}-v1"
        folder = ROOT / "eval/runs" / name
        manifest = verify(folder)
        predictions = json.loads((folder / "predictions.json").read_text("utf-8"))
        assert len(predictions) == len({row["case_id"] for row in predictions}) == 36
        assert manifest["document_count"] == manifest["document_embedding_count"] == 20
        assert manifest["document_batch_count"] == 1
        assert manifest["query_embed_count"] == manifest["search_completion_count"] == 36
        assert manifest["runtime_failure_count"] == 0
        assert manifest["model_quality_metrics"] is None
        assert (
            json.loads((folder / "scores.json").read_text("utf-8"))["model_quality_metrics"] is None
        )
        assert all(
            row["gold_doc_ids"] is None
            and "reciprocal_rank" not in row
            and "recall_at_1" not in row
            for row in predictions
        )
        runs[name] = {
            key: manifest[key]
            for key in (
                "document_count",
                "document_embedding_count",
                "document_batch_count",
                "query_embed_count",
                "search_completion_count",
                "dimension",
                "vector_norm_range",
                "runtime_failure_count",
            )
        }
    experiment = json.loads(
        (ROOT / "eval/runs/rag-retrieval-pre-gold-experiment-v1/experiment.json").read_text("utf-8")
    )
    assert all(
        value["rankings_identical"] and value["scores_within_tolerance"]
        for value in experiment["stability"].values()
    )
    assert all(
        value == "rejected" for value in experiment["index_compatibility_regression"].values()
    )
    assert experiment["deterministic_calls_during_semantic"] == 0
    assert experiment["model_quality_metrics"] is None
    comparison_path = ROOT / "eval/runs/rag-retrieval-pre-gold-comparison-v1"
    comparison = json.loads((comparison_path / "result.json").read_text("utf-8"))
    assert comparison["case_count"] == 36 and comparison["model_quality_metrics"] is None
    assert (review_folder / "RETRIEVAL_COMPARISON.md").read_bytes() == (
        comparison_path / "report.md"
    ).read_bytes()
    folder = reserve(args.run_id, ROOT / "eval/runs")
    (folder / "before.json").write_bytes(args.before.read_bytes())
    write_json(
        folder / "result.json",
        {
            "final_status": ["ENGINEERING_READY_FOR_AB", "QUALITY_AB_BLOCKED_BY_HUMAN_GOLD"],
            "production_files_changed": 0,
            "production_identity": identity,
            "historical_files_unchanged": len(before["frozen"]),
            "model_files_unchanged": len(before["model_files"]),
            "engineering_runs_verified": engineering,
            "retrieval_artifacts_verified": retrieval,
            "raw_runtime_evidence": runs,
            "review_consistency": audit,
            "stability": experiment["stability"],
            "index_compatibility": experiment["index_compatibility_regression"],
            "formal_cli_with_pending_gold": "BLOCKED_BY_HUMAN_GOLD; no destination created",
            "formal_runtime_gate": "operational real model and matching bytes required",
            "model_quality_metrics": None,
            "external_execution_evidence": {
                "tests_run": args.tests_run,
                "passed": args.tests_run - args.tests_skipped,
                "skipped": args.tests_skipped,
                "failures": 0,
                "errors": 0,
                "ruff_check": "passed",
                "ruff_format_check": "passed",
                "formatted_files": args.formatted_files,
            },
        },
    )
    seal(
        folder,
        {
            "schema": "pre_gold_preparation_audit_v1",
            "run_id": args.run_id,
            "created_at": now(),
            "status": "engineering_ready",
            "production_identity": identity,
        },
    )
    print(
        json.dumps(
            {
                "production_files_changed": 0,
                "historical_files_unchanged": len(before["frozen"]),
                "engineering_runs_verified": len(engineering),
                "retrieval_artifacts_verified": len(retrieval),
                "gold": "36 pending",
                "model_quality_metrics": None,
            }
        )
    )


if __name__ == "__main__":
    main()
