"""Seal full-test output and verify all immutable history for Phase 18."""

import argparse
import json
import re
from pathlib import Path

from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, now, production_identity, verify_run, write_json


def run(run_id, test_log):
    source = production_identity()
    history = []
    for folder in sorted((ROOT / "eval/runs").iterdir()):
        if (folder / "manifest.json").is_file():
            if verify_run(folder):
                raise ValueError(f"Invalid run: {folder.name}")
            history.append(folder.name)
        elif (folder / "retrieval_manifest.json").is_file():
            verify(folder)
            history.append(folder.name)
    smoke = ROOT / "eval/runs/local-app-persistence-semantic-smoke-v1"
    evidence = json.loads((smoke / "result.json").read_text("utf-8"))
    if (
        verify(smoke)["production_identity"] != source
        or evidence["status"] != "operational"
        or evidence["business_llm_calls"] != 0
        or evidence["deterministic_provider_calls"] != 0
    ):
        raise ValueError("Source-bound real startup evidence required")
    durable = ROOT / "eval/runs/ticket-persistence-durable-v1"
    result = json.loads((durable / "result.json").read_text("utf-8"))
    if verify(durable)["production_identity"] != source or result["unexpected_regression"]:
        raise ValueError("Source-bound durable Agent evidence required")
    text = test_log.read_text("utf-8-sig")
    summary = re.search(r"Ran (\d+) tests in ([0-9.]+)s\s+OK \(skipped=(\d+)\)\s*$", text)
    if summary is None:
        raise ValueError("Successful full unittest output required")
    folder = reserve(run_id, ROOT / "eval/runs")
    write_json(
        folder / "result.json",
        {
            "status": "completed",
            "historical_runs_verified": len(history),
            "unittest": {
                "ran": int(summary[1]),
                "passed": int(summary[1]) - int(summary[3]),
                "skipped": int(summary[3]),
            },
            "model_quality_metrics": None,
        },
    )
    write_json(folder / "historical_integrity.json", history)
    (folder / "unittest.txt").write_text(text, encoding="utf-8")
    seal(
        folder,
        {
            "schema": "ticket_persistence_verification_v1",
            "created_at": now(),
            "production_identity": source,
            "model_quality_metrics": None,
        },
    )
    verify(folder)
    print(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--test-log", type=Path, required=True)
    args = parser.parse_args()
    run(args.run_id, args.test_log)
