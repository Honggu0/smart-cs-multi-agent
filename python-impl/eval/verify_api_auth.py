"""Seal auth evidence, full unittest output, and immutable historical integrity checks."""

import argparse
import json
import re
from pathlib import Path

from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, now, production_identity, verify_run, write_json


def run(run_id: str, test_log: Path, smoke: Path):
    history = []
    for folder in sorted((ROOT / "eval/runs").iterdir()):
        if (folder / "manifest.json").is_file():
            if verify_run(folder):
                raise ValueError(f"Invalid engineering run: {folder.name}")
            history.append({"run_id": folder.name, "kind": "engineering", "verified": True})
        elif (folder / "retrieval_manifest.json").is_file():
            verify(folder)
            history.append({"run_id": folder.name, "kind": "sealed_artifact", "verified": True})
    before = ROOT / "eval/runs/api-auth-boundary-before-v1"
    after = ROOT / "eval/runs/api-auth-boundary-v1"
    verify(before)
    verify(after)
    prior = json.loads((before / "result.json").read_text("utf-8"))
    current = json.loads((after / "result.json").read_text("utf-8"))
    if len(prior) != 4 or [r["case_id"] for r in prior] != [r["case_id"] for r in current]:
        raise ValueError("Auth boundary inventory mismatch")
    for left, right in zip(prior, current):
        if left["http_status"] != 200 or right["http_status"] not in (401, 403):
            raise ValueError("Unexpected authentication drift")
        if any(
            right[key]
            for key in (
                "graph_call_count",
                "memory_read_count",
                "memory_write_count",
                "private_history_visible",
            )
        ):
            raise ValueError("Denied request accessed business state")
    source = production_identity()
    if verify(after)["production_identity"] != source:
        raise ValueError("Boundary result does not bind to current production")
    smoke_manifest = verify(smoke)
    smoke_result = json.loads((smoke / "result.json").read_text("utf-8"))
    if (
        smoke_manifest["production_identity"] != source
        or smoke_result["status"] != "operational"
        or smoke_result["business_llm_calls"] != 0
        or smoke_result["deterministic_provider_calls"] != 0
    ):
        raise ValueError("Real local app smoke is missing or not source-bound")
    text = test_log.read_text("utf-8-sig")
    summary = re.search(r"Ran (\d+) tests in ([0-9.]+)s\s+OK \(skipped=(\d+)\)\s*$", text)
    if summary is None:
        raise ValueError("Successful full unittest log required")
    folder = reserve(run_id, ROOT / "eval/runs")
    result = {
        "status": "completed",
        "boundary_changes": [
            {
                "case_id": left["case_id"],
                "before": left,
                "after": right,
                "kind": "intentional_behavior_change",
            }
            for left, right in zip(prior, current)
        ],
        "unittest": {
            "ran": int(summary[1]),
            "skipped": int(summary[3]),
            "passed": int(summary[1]) - int(summary[3]),
        },
        "local_app_smoke_run": smoke.name,
        "metadata_note": "local-app-auth-semantic-smoke-v2 supersedes v1 generic environment labels; both runtime executions succeeded",
        "model_quality_metrics": None,
    }
    write_json(folder / "result.json", result)
    write_json(folder / "historical_integrity.json", history)
    (folder / "unittest.txt").write_text(text, encoding="utf-8")
    seal(
        folder,
        {
            "schema": "api_auth_verification_v1",
            "status": "completed",
            "production_identity": source,
            "created_at": now(),
            "model_quality_metrics": None,
        },
    )
    verify(folder)
    print(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--test-log", type=Path, required=True)
    parser.add_argument("--smoke", type=Path, required=True)
    args = parser.parse_args()
    run(args.run_id, args.test_log, args.smoke)


if __name__ == "__main__":
    main()
