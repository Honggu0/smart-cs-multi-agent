"""Verify historical preservation and current pending review/runtime artifacts."""

import argparse
import json
from collections import Counter

from eval.retrieval.dataset import load_dataset
from eval.retrieval.review import ReviewPacket
from eval.retrieval.run import verify
from eval.run import ROOT, now, production_identity, sha256, verify_run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    before = json.loads((ROOT / args.before).read_text("utf-8"))
    identity = production_identity()
    assert identity == before["identity"], "Production files changed"
    changes = [
        name
        for name, digest in before["frozen"].items()
        if not (ROOT / name).is_file() or sha256(ROOT / name) != digest
    ]
    assert not changes, changes
    engineering, retrieval = {}, {}
    for folder in sorted((ROOT / "eval/runs").iterdir()):
        if not folder.is_dir():
            continue
        if (folder / "manifest.json").exists():
            assert not verify_run(folder), folder.name
            engineering[folder.name] = "verified"
        if (folder / "retrieval_manifest.json").exists():
            retrieval[folder.name] = verify(folder)["status"]
    manifest, docs, queries = load_dataset(ROOT / "eval/datasets/rag-dev-v1")
    packet = ReviewPacket.model_validate_json(
        (ROOT / "eval/reviews/rag-dev-v1-review-v1/review.json").read_text("utf-8")
    )
    assert manifest.review_status == "pending_human_review"
    assert all(row.review_status == "pending" for row in packet.queries)
    for query, row in zip(queries, packet.queries):
        assert query.case_id == row.case_id
        assert query.relevant_doc_ids == row.relevant_doc_ids
        assert query.answerable == row.answerable
    checks = {}
    for name, artifact in [
        ("rag-review-gate-deterministic-v1", "scores.json"),
        ("semantic-runtime-smoke-review-gate-v1", "result.json"),
        ("rag-review-gate-comparison-v1", "result.json"),
    ]:
        result = json.loads((ROOT / f"eval/runs/{name}/{artifact}").read_text("utf-8"))
        assert result["model_quality_metrics"] is None
        checks[name] = {"status": retrieval[name], "model_quality_metrics": None}
    evidence = {
        "created_at": now(),
        "production_identity": identity,
        "production_unchanged": True,
        "historical_files_unchanged": len(before["frozen"]),
        "engineering_runs_verified": engineering,
        "retrieval_artifacts_verified": retrieval,
        "dataset": {
            "manifest": manifest.model_dump(),
            "document_count": len(docs),
            "query_count": len(queries),
            "review_counts": dict(Counter(row.review_status for row in packet.queries)),
            "human_decisions_applied": False,
        },
        "new_run_checks": checks,
        "formal_comparison": "pending_prerequisites",
        "model_quality_metrics": None,
    }
    with (ROOT / args.output).open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")
    print(
        json.dumps(
            {
                "old_files_unchanged": len(before["frozen"]),
                "engineering_runs_verified": len(engineering),
                "retrieval_artifacts_verified": len(retrieval),
                "production_sha256": identity["aggregate_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
