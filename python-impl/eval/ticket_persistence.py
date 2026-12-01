"""Characterize durable storage through the existing Ticket Agent/tool adapter."""

import argparse
import asyncio
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from eval.adapters import ticket
from eval.metrics.behavior_diff import compare_behavior
from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, environment_snapshot, load_cases, now, production_identity, write_json
from eval.safety import offline_execution
from eval.schemas import ActionChangeExpectation, CaseResult
from mcp.sqlite_ticket_store import SQLiteTicketStore
from mcp.ticket_store import TicketStore


async def run(run_id):
    source = production_identity()
    contract = json.loads(
        (ROOT / "eval/contracts/ticket-persistence-regression-v1.json").read_text("utf-8")
    )
    before = {
        item["case_id"]: item["observed"]
        for item in map(
            json.loads,
            (ROOT / "eval/runs/ticket-persistence-before-v1/predictions.jsonl")
            .read_text("utf-8")
            .splitlines(),
        )
    }
    records = []
    with tempfile.TemporaryDirectory() as temporary, offline_execution():
        for case in load_cases():
            if case.suite != "ticket":
                continue
            store = SQLiteTicketStore(Path(temporary) / (case.case_id + ".sqlite3"))
            with patch.object(ticket, "TicketStore", return_value=store):
                observation = await ticket.execute(case)
            expectation = ActionChangeExpectation.model_validate(
                contract["expectations"][case.case_id]
            )
            comparison = compare_behavior(
                CaseResult(
                    case=case,
                    observation=observation,
                    current_behavior_matches=False,
                    mismatches=[],
                ),
                before[case.case_id],
                expectation,
            )
            records.append(
                {
                    "case_id": case.case_id,
                    "observed": observation.observed,
                    "raw": observation.raw,
                    "errors": observation.errors,
                    "comparison": comparison,
                }
            )
        memory = TicketStore()
        old_ticket = memory.create("general", "medium", "restart marker", "details", "owner-a")
        memory_after = TicketStore().query(old_ticket["ticket_id"], "owner-a")
        path = Path(temporary) / "restart.sqlite3"
        durable = SQLiteTicketStore(path)
        saved = durable.create("general", "medium", "restart marker", "details", "owner-a")
        reopened = SQLiteTicketStore(path)
        restored = reopened.query(saved["ticket_id"], "owner-a")
        denied = reopened.query(saved["ticket_id"], "owner-b")
        assert memory_after.status == "not_found"
        assert restored.ticket == saved and denied.ticket is None and denied.status == "forbidden"
        restart = {
            "case_id": "ticket.repository_restart",
            "before": {"status": memory_after.status, "classification": "KNOWN_RISK"},
            "after": {"status": restored.status, "fields_preserved": restored.ticket == saved},
            "cross_owner_status": denied.status,
            "kind": "intentional_behavior_change",
        }
    regressions = sum(r["comparison"]["kind"] == "unexpected_regression" for r in records)
    if regressions or production_identity() != source:
        raise ValueError("Durable Agent behavior regression or source changed")
    folder = reserve(run_id, ROOT / "eval/runs")
    write_json(
        folder / "result.json",
        {
            "status": "completed",
            "ticket_cases": len(records),
            "unexpected_regression": regressions,
            "restart": restart,
            "model_quality_metrics": None,
        },
    )
    write_json(folder / "predictions.json", records)
    environment = environment_snapshot()
    environment["database"] = "isolated temporary SQLite; no credentials captured"
    write_json(folder / "environment.json", environment)
    seal(
        folder,
        {
            "schema": "ticket_persistence_v1",
            "created_at": now(),
            "production_identity": source,
            "model_quality_metrics": None,
        },
    )
    verify(folder)
    print(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    asyncio.run(run(parser.parse_args().run_id))


if __name__ == "__main__":
    main()
