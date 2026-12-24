"""Immutable HTTP boundary characterization using synthetic principals, no model calls."""

import argparse
import asyncio
import importlib
from contextlib import ExitStack
from unittest.mock import AsyncMock, patch

import httpx

from eval.retrieval.run import reserve, seal, verify
from eval.run import ROOT, environment_snapshot, now, production_identity, write_json
from eval.safety import offline_execution


async def collect(stage):
    with ExitStack() as stack:
        for name, value in [
            ("dotenv.load_dotenv", False),
            ("memory.long_term.LongTermMemory", AsyncMock()),
            ("memory.short_term.ShortTermMemory", AsyncMock()),
            ("mcp.mcp_server.create_default_tools", AsyncMock()),
        ]:
            stack.enter_context(patch(name, return_value=value))
        api = importlib.import_module("api.main")
        memory = AsyncMock()
        memory.get_history.return_value = [{"role": "user", "content": "synthetic-private-history"}]
        graph = AsyncMock()
        graph.ainvoke.return_value = {
            "final_response": "synthetic-reply",
            "intent": "unknown",
            "compliance_passed": False,
            "trace_steps": [],
        }
        stack.enter_context(patch.object(api, "graph", graph))
        stack.enter_context(patch.object(api, "short_term_memory", memory))
        if stage == "after":
            from eval.fixtures.auth import settings

            config = settings()
            stack.enter_context(patch("api.auth.get_auth_settings", return_value=config))
            stack.enter_context(patch.object(api, "get_auth_settings", return_value=config))
            session = config.create_session("synthetic-a")
        else:
            session = "synthetic-legacy-session"
        specs = [
            (
                "api.auth.unauthenticated_chat",
                "POST",
                "/api/chat",
                {"message": "synthetic", "user_id": "synthetic-a"},
                {},
            ),
            ("api.auth.unauthenticated_history", "GET", f"/api/history/{session}", None, {}),
            (
                "api.auth.spoofed_user",
                "POST",
                "/api/chat",
                {"message": "synthetic", "user_id": "synthetic-a"},
                {"Authorization": "Bearer synthetic-b-token"},
            ),
            (
                "api.auth.cross_owner_history",
                "GET",
                f"/api/history/{session}",
                None,
                {"Authorization": "Bearer synthetic-b-token"},
            ),
        ]
        records = []
        with offline_execution():
            async with httpx.AsyncClient(
                transport=httpx.ASGITransport(app=api.app), base_url="http://test"
            ) as client:
                for case_id, method, url, body, headers in specs:
                    memory.reset_mock()
                    graph.reset_mock()
                    response = await client.request(method, url, json=body, headers=headers)
                    record = {
                        "case_id": case_id,
                        "http_status": response.status_code,
                        "graph_call_count": graph.ainvoke.await_count,
                        "memory_write_count": memory.add_message.await_count,
                        "memory_read_count": memory.get_history.await_count,
                        "private_history_visible": "synthetic-private-history" in response.text,
                        "graph_user_id": graph.ainvoke.call_args.args[0]["user_id"]
                        if graph.ainvoke.call_args
                        else None,
                        "raw_response": response.json(),
                        "classification": "KNOWN_RISK"
                        if stage == "before"
                        else "intentional_behavior_change",
                    }
                    if stage == "after":
                        expected = 401 if "unauthenticated" in case_id else 403
                        if (
                            response.status_code != expected
                            or record["graph_call_count"]
                            or record["memory_write_count"]
                            or record["memory_read_count"]
                            or record["private_history_visible"]
                        ):
                            raise AssertionError(
                                "Authentication must fail before graph/memory access"
                            )
                    records.append(record)
        return records


async def run(run_id, stage):
    identity = production_identity()
    records = await collect(stage)
    if production_identity() != identity:
        raise RuntimeError("Production changed during characterization")
    folder = reserve(run_id, ROOT / "eval/runs")
    write_json(folder / "result.json", records)
    write_json(folder / "environment.json", environment_snapshot())
    seal(
        folder,
        {
            "schema": "api_auth_boundary_v1",
            "stage": stage,
            "created_at": now(),
            "status": "completed",
            "production_identity": identity,
            "model_quality_metrics": None,
        },
    )
    verify(folder)
    return folder


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--stage", choices=["before", "after"], required=True)
    args = parser.parse_args()
    print(asyncio.run(run(args.run_id, args.stage)))


if __name__ == "__main__":
    main()
