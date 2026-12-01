"""One-command reviewed-Gold A/B; no scoring until both raw executions succeed."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from eval.retrieval.analysis import formal_analysis, formal_report
from eval.retrieval.dataset import GoldReviewRequired, load_dataset, require_reviewed_dataset
from eval.retrieval.identity import (
    experiment_environment,
    model_identity,
    offline_configuration,
    verified_model_runtime,
)
from eval.retrieval.review import finalize_review, validated_packet
from eval.retrieval.run import reserve, run_retrieval, seal
from eval.run import ROOT, harness_identity, now, production_identity, sha256, write_json
from eval.safety import offline_execution
from memory.embeddings import (
    DeterministicTestEmbeddingProvider,
    SentenceTransformersEmbeddingProvider,
)


def formal_ab(
    run_id,
    dataset,
    model,
    runtime_evidence,
    model_evidence,
    *,
    finalize_from=None,
    review_packet=None,
    output_root=ROOT / "eval/runs",
):
    # Fail before reserving an experiment or loading models. No automatic Gold decisions.
    if finalize_from is not None:
        if review_packet is None:
            raise GoldReviewRequired("Explicit human review packet required")
        validated_packet(finalize_from, review_packet)
        if dataset.exists():
            raise FileExistsError("Reviewed version already exists; omit --finalize-from to reuse")
    else:
        require_reviewed_dataset(dataset, dataset / "human_review.json")
    offline_configuration(model)
    binding = verified_model_runtime(model, runtime_evidence, model_evidence)
    if finalize_from is not None:
        finalize_review(finalize_from, review_packet, dataset)
    require_reviewed_dataset(dataset, dataset / "human_review.json")
    manifest, _, queries = load_dataset(dataset)
    folder = reserve(run_id, output_root)
    identity = production_identity()
    experiment = {
        "dataset_identity": manifest.model_dump(),
        "review_sha256": manifest.reviews_sha256,
        "human_review_sha256": sha256(dataset / "human_review.json"),
        "semantic_provider": binding,
        "environment": experiment_environment(),
        "production_identity": identity,
        "harness_identity": harness_identity(),
        "scope": "embedding-only reviewed development benchmark",
        "quality_release_policy": "No metrics until both complete raw runs and gates validate",
    }
    write_json(folder / "preflight.json", experiment)
    try:
        with offline_execution(), TemporaryDirectory() as temporary:
            root = Path(temporary)
            deterministic = DeterministicTestEmbeddingProvider()
            semantic = SentenceTransformersEmbeddingProvider(str(Path(model).resolve()))
            if semantic.dimension != binding["dimension"]:
                raise ValueError("Provider dimension differs from operational runtime")
            raw_manifests, raw_predictions = [], []
            for label, provider in (("deterministic", deterministic), ("semantic", semantic)):
                raw_manifests.append(
                    run_retrieval(label, dataset, provider, score=False, output_root=root)
                )
                for path in (root / label).iterdir():
                    if path.is_file():
                        (folder / f"{label}_{path.name}").write_bytes(path.read_bytes())
                raw_predictions.append(
                    json.loads((root / label / "predictions.json").read_text("utf-8"))
                )
            for key in ("dataset_identity", "experiment_controls", "production_identity"):
                if raw_manifests[0][key] != raw_manifests[1][key]:
                    raise ValueError(f"Frozen A/B control mismatch: {key}")
            if not all(
                row["search_completion_count"] == len(queries)
                and row["runtime_status"] == "operational"
                and row["runtime_failure_count"] == 0
                for row in raw_manifests
            ):
                raise ValueError("Both raw retrieval runs must complete before scoring")
        # Re-check all gates/bytes after execution, before any metric is computed.
        require_reviewed_dataset(dataset, dataset / "human_review.json")
        current_manifest, _, current_queries = load_dataset(dataset)
        if current_manifest != manifest or production_identity() != identity:
            raise ValueError("Reviewed dataset/production changed during experiment")
        if model_identity(model) != {
            key: binding[key] for key in ("model_path", "model_file_sha256")
        }:
            raise ValueError("Model bytes changed during experiment")
        result = formal_analysis(current_queries, *raw_predictions)
        experiment.update(
            experiment_controls=raw_manifests[0]["experiment_controls"],
            deterministic_provider={
                key: raw_manifests[0][key]
                for key in ("provider_name", "model_name", "dimension", "label")
            },
        )
        write_json(folder / "experiment.json", experiment)
        for name in (
            "manifest.json",
            "corpus.jsonl",
            "queries.jsonl",
            "reviews.json",
            "human_review.json",
        ):
            (folder / f"reviewed_{name}").write_bytes((dataset / name).read_bytes())
        write_json(folder / "comparison.json", result)
        write_json(folder / "case_diffs.json", result["case_diffs"])
        write_json(folder / "unanswerable_behavior.json", result["unanswerable_behavior"])
        (folder / "report.md").write_text(formal_report(result), encoding="utf-8")
        write_json(
            folder / "result.json",
            {
                "status": "completed",
                "model_quality_metrics": {
                    "deterministic": result["deterministic"],
                    "semantic": result["semantic"],
                    "delta": result["metric_delta"],
                },
            },
        )
        write_json(folder / "errors.json", [])
        seal(
            folder,
            {
                "schema": "reviewed_embedding_ab_v1",
                "run_id": run_id,
                "created_at": now(),
                "status": "completed",
                "production_identity": identity,
            },
        )
        return folder
    except Exception as exc:
        write_json(folder / "result.json", {"status": "failed", "model_quality_metrics": None})
        write_json(
            folder / "errors.json",
            [{"exception_type": type(exc).__name__, "exception_text_withheld": True}],
        )
        seal(
            folder,
            {
                "schema": "reviewed_embedding_ab_v1",
                "run_id": run_id,
                "created_at": now(),
                "status": "failed",
                "production_identity": identity,
            },
        )
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--model", type=Path, default=Path("D:/develop/model/bge-large-zh-v1.5"))
    parser.add_argument(
        "--runtime-evidence", type=Path, default=ROOT / "eval/runs/semantic-runtime-local-bge-v1"
    )
    parser.add_argument(
        "--model-evidence", type=Path, default=ROOT / "eval/runs/local-bge-semantic-validation-v1"
    )
    parser.add_argument("--finalize-from", type=Path)
    parser.add_argument("--review-packet", type=Path)
    args = parser.parse_args()
    try:
        folder = formal_ab(
            args.run_id,
            args.dataset,
            args.model,
            args.runtime_evidence,
            args.model_evidence,
            finalize_from=args.finalize_from,
            review_packet=args.review_packet,
        )
    except GoldReviewRequired:
        print("BLOCKED_BY_HUMAN_GOLD; model_quality_metrics=null")
        raise SystemExit(2) from None
    print(f"Formal reviewed A/B completed: {folder / 'report.md'}")


if __name__ == "__main__":
    main()
