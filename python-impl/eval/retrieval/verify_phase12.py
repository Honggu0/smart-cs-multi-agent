"""Preserve existing engineering runs and independently verify retrieval artifacts."""

import json

from eval.retrieval.dataset import load_dataset
from eval.retrieval.run import verify
from eval.run import ROOT, production_identity, sha256, verify_run, write_json


def main():
    path = ROOT / ".phase12-before.json"
    before = json.loads(path.read_text("utf-8"))
    identity = production_identity()
    assert identity == before["identity"], "Production source/config/dependency behavior changed"
    changes = [
        name
        for name, digest in before["frozen"].items()
        if not (ROOT / name).is_file() or sha256(ROOT / name) != digest
    ]
    assert not changes, changes
    engineering = {}
    retrieval = {}
    for folder in sorted((ROOT / "eval/runs").iterdir()):
        if not folder.is_dir():
            continue
        if (folder / "manifest.json").exists():
            assert not verify_run(folder), folder.name
            engineering[folder.name] = "verified"
        if (folder / "retrieval_manifest.json").exists():
            retrieval[folder.name] = verify(folder)["status"]
    manifest, documents, queries = load_dataset(ROOT / "eval/datasets/rag-dev-v1")
    assert manifest.review_status == "pending_human_review"
    for name in [
        "rag-retrieval-deterministic-v1",
        "rag-retrieval-semantic-v1",
        "rag-retrieval-comparison-v1",
    ]:
        folder = ROOT / f"eval/runs/{name}"
        artifact = folder / (
            "scores.json" if name == "rag-retrieval-deterministic-v1" else "result.json"
        )
        assert json.loads(artifact.read_text("utf-8"))["metrics"] is None
    write_json(
        ROOT / "eval/runs/rag-retrieval-validation-checks.json",
        {
            "production_identity": identity,
            "production_changed_files": [],
            "original_artifact_files_unchanged": len(before["frozen"]),
            "old_artifact_changes": changes,
            "engineering_run_verification": engineering,
            "retrieval_run_verification": retrieval,
            "dataset_identity": manifest.model_dump(),
            "categories": sorted({doc.category for doc in documents}),
            "query_types": sorted({query.query_type for query in queries}),
            "external_execution_evidence": {
                "tests_run": 261,
                "passed": 260,
                "skipped": 1,
                "failures": 0,
                "errors": 0,
                "ruff_check": "passed",
                "ruff_format_check": "passed",
            },
            "semantic_runtime_status": "runtime_blocked",
            "gold_status": "pending_human_review",
            "model_quality_metrics": None,
            "observed_gpu_hardware_not_cuda_runtime": {
                "name": "NVIDIA GeForce MX250",
                "memory_mib": 2048,
                "driver": "576.52",
            },
        },
    )
    path.unlink()
    print(
        json.dumps(
            {
                "engineering_runs_verified": len(engineering),
                "retrieval_artifacts_verified": len(retrieval),
                "old_files_unchanged": len(before["frozen"]),
                "production_sha256": identity["aggregate_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
