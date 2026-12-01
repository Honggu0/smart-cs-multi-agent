"""Seal offline Ticket tool evidence and verify all previously frozen artifacts."""

import argparse
import asyncio
import json
from pathlib import Path

from agents.ticket_handler import TicketHandlerAgent, TicketStore
from eval.adapters.common import initial_state, state_snapshot
from eval.fixtures.fake_llm import FakeLLM
from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, environment_snapshot, now, production_identity, verify_run, write_json
from eval.safety import offline_execution
from mcp.ticket_tools import create_ticket_client


async def collect():
    store = TicketStore()
    client = create_ticket_client(store)
    cases = []
    create = {
        "action": "create",
        "summary": "synthetic tool summary",
        "details": "synthetic tool details",
    }
    with offline_execution():
        denied = await client.server.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": "public",
                "method": "tools/call",
                "params": {"name": "ticket_create", "arguments": create},
            }
        )
        cases.append(
            {
                "case_id": "ticket.mcp.public_unauthenticated_create",
                "classification": "intentional_behavior_change",
                "raw_response": denied,
                "side_effect_count": len(store._tickets),
            }
        )
        if denied["result"]["success"] is not False or store._tickets:
            raise AssertionError("Unidentified public tool call must fail closed")
        result = await TicketHandlerAgent(
            FakeLLM([json.dumps(create)]), tool_client=client
        ).process(initial_state("synthetic create"))
        ticket = store.query_by_user("fixture-user-a")[0]
        if len(store._tickets) != 1 or result["ticket_action_result"]["status"] != "success":
            raise AssertionError("Validated create must write once")
        cases.append(
            {
                "case_id": "ticket.mcp.valid_create",
                "side_effect_count": 1,
                "raw_state": state_snapshot(result),
            }
        )
        for case_id, requester, ticket_id, status in [
            ("ticket.mcp.same_owner", "fixture-user-a", ticket["ticket_id"], "success"),
            ("ticket.mcp.cross_owner", "fixture-user-b", ticket["ticket_id"], "forbidden"),
            ("ticket.mcp.not_found", "fixture-user-a", "synthetic-missing", "not_found"),
        ]:
            before = len(store._tickets)
            reply = await client.query(ticket_id, requester)
            record = {
                "case_id": case_id,
                "side_effect_count": len(store._tickets) - before,
                "raw_response": reply.model_dump(mode="json"),
            }
            if reply.status != status or record["side_effect_count"] != 0:
                raise AssertionError("Query authorization or no-write invariant failed")
            if status != "success" and reply.ticket is not None:
                raise AssertionError("Denied query returned content")
            cases.append(record)
    return {"cases": cases, "tool_call_log": client.server.get_call_log(), "network_calls": 0}


async def run(run_id: str, test_log: Path):
    # Every immutable prior run must still verify, independently of current source identity.
    integrity = []
    for folder in sorted((ROOT / "eval/runs").iterdir()):
        if (folder / "manifest.json").is_file():
            problems = verify_run(folder)
            if problems:
                raise ValueError(f"Invalid historical engineering artifact: {folder.name}")
            integrity.append({"run_id": folder.name, "kind": "engineering", "verified": True})
        elif (folder / "retrieval_manifest.json").is_file():
            verify(folder)
            integrity.append({"run_id": folder.name, "kind": "sealed_artifact", "verified": True})
    text = test_log.read_text("utf-8-sig")
    if "OK (skipped=1)" not in text or "FAILED (" in text:
        raise ValueError("A successful full unittest log is required")
    before_identity = production_identity()
    result = await collect()
    if production_identity() != before_identity:
        raise RuntimeError("Source changed during verification")
    folder = reserve(run_id, ROOT / "eval/runs")
    write_json(folder / "result.json", result)
    write_json(folder / "historical_integrity.json", integrity)
    write_json(folder / "environment.json", environment_snapshot())
    (folder / "unittest.txt").write_text(text, encoding="utf-8")
    seal(
        folder,
        {
            "schema": "ticket_mcp_verification_v1",
            "status": "completed",
            "created_at": now(),
            "production_identity": before_identity,
            "model_quality_metrics": None,
            "scope": "in-process JSON-RPC ticket tools, not remote MCP or login authentication",
        },
    )
    verify(folder)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--test-log", type=Path, required=True)
    args = parser.parse_args()
    print(asyncio.run(run(args.run_id, args.test_log)))


if __name__ == "__main__":
    main()
