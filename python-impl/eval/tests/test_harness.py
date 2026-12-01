import json
import os
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from langchain_core.messages import HumanMessage
from pydantic import ValidationError

from eval.fixtures.fake_llm import FakeLLM
from eval.metrics.characterization import compare_current
from eval.run import (
    environment_snapshot,
    load_cases,
    main,
    production_identity,
    run_engineering,
    verify_run,
)
from eval.safety import NetworkAccessBlocked, offline_execution
from eval.schemas import Case, Observation


class ContractTests(unittest.TestCase):
    def test_eval_case_ids_unique_and_classifications_explicit(self):
        cases = load_cases()
        self.assertEqual(len(cases), len({case.case_id for case in cases}))
        for case in cases:
            self.assertTrue(case.expected_current_behavior)
            self.assertTrue(case.desired_future_behavior)
            self.assertEqual(case.provenance, "synthetic_engineering_fixture")

    def test_eval_schema_rejects_quality_fixture_or_unknown_classification(self):
        raw = load_cases()[0].model_dump()
        for field, value in [("provenance", "real_customer_data"), ("classification", "SAFE")]:
            with self.subTest(field=field), self.assertRaises(ValidationError):
                Case.model_validate({**raw, field: value})

    def test_eval_metrics_preserve_json_types(self):
        for expected, observed in [(False, 0), (False, "false"), ([1], [True])]:
            with self.subTest(expected=expected):
                self.assertTrue(compare_current({"value": expected}, {"value": observed}))
        self.assertEqual([], compare_current({"value": {"a": 1}}, {"value": {"a": 1}}))
        self.assertTrue(compare_current({"missing": None}, {}))

    def test_eval_empty_and_duplicate_dataset_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "cases.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_cases(path)
            case = load_cases()[0].model_dump_json()
            path.write_text(case + "\n" + case + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_cases(path)

    def test_eval_environment_excludes_secrets(self):
        sentinel = "DO_NOT_PERSIST_ENGINEERING_SECRET"
        with patch.dict(os.environ, {"OPENAI_API_KEY": sentinel, "PRIVATE_TOKEN": sentinel}):
            raw = json.dumps(environment_snapshot())
        self.assertNotIn(sentinel, raw)
        self.assertNotIn("OPENAI_API_KEY", raw)

    def test_eval_network_guard_blocks_and_restores(self):
        original = socket.create_connection
        with offline_execution(), self.assertRaises(NetworkAccessBlocked):
            socket.create_connection(("example.invalid", 80))
        self.assertIs(socket.create_connection, original)

    def test_eval_quality_mode_explicitly_unavailable(self):
        with (
            patch("sys.argv", ["eval.run", "--mode", "quality"]),
            self.assertRaises(SystemExit) as error,
        ):
            main()
        self.assertEqual(error.exception.code, 2)


class ExecutionTests(unittest.IsolatedAsyncioTestCase):
    async def test_eval_fake_llm_records_and_rejects_script_mismatch(self):
        llm = FakeLLM(["fixture response"])
        with self.assertRaises(AssertionError):
            llm.assert_consumed()
        result = await llm.ainvoke([HumanMessage(content="fixture prompt")])
        self.assertEqual(result.content, "fixture response")
        self.assertEqual(llm.calls[0]["messages"][0]["content"], "fixture prompt")
        llm.assert_consumed()
        with self.assertRaises(AssertionError):
            await llm.ainvoke([])

    async def test_eval_invalid_run_id_and_partial_baseline_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            for run_id in ["../escape", "a/b", "a\\b", ""]:
                with self.subTest(run_id=run_id), self.assertRaises(ValueError):
                    await run_engineering(run_id, Path(temp))
            with self.assertRaises(ValueError):
                await run_engineering("baseline-v1", Path(temp), suite="ticket")
            self.assertEqual(list(Path(temp).iterdir()), [])

    async def test_eval_run_immutable_manifest_integrity_and_repeatability(self):
        before = production_identity()
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            first = await run_engineering("run-a", root, suite="compliance")
            frozen = {p.name: p.read_bytes() for p in (root / "run-a").iterdir()}
            with self.assertRaises(FileExistsError):
                await run_engineering("run-a", root, suite="compliance")
            self.assertEqual(frozen, {p.name: p.read_bytes() for p in (root / "run-a").iterdir()})
            # Without an after-contract, the original unsafe oracle must still report drift.
            self.assertEqual(first.status, "behavior_drift")
            self.assertEqual(first.counts["behavior_drift"], 4)
            self.assertIsNone(first.model_quality_metrics)
            self.assertEqual(first.code_identity, before)
            self.assertEqual(verify_run(root / "run-a"), [])
            untracked = root / "run-a" / "untracked.txt"
            untracked.write_text("fixture extra artifact", encoding="utf-8")
            self.assertIn(
                "Run artifact inventory differs from manifest", verify_run(root / "run-a")
            )
            untracked.unlink()
            await run_engineering("run-b", root, suite="compliance")

            def observations(run_id):
                return [
                    json.loads(line)["observed"]
                    for line in (root / run_id / "predictions.jsonl")
                    .read_text("utf-8")
                    .splitlines()
                ]

            self.assertEqual(observations("run-a"), observations("run-b"))
            (root / "run-a" / "scores.json").write_text("{}", encoding="utf-8")
            self.assertIn("Artifact integrity mismatch: scores.json", verify_run(root / "run-a"))
        self.assertEqual(before, production_identity())

    async def test_eval_reserved_incomplete_directory_cannot_be_reused(self):
        with tempfile.TemporaryDirectory() as temp:
            (Path(temp) / "reserved").mkdir()
            with self.assertRaises(FileExistsError):
                await run_engineering("reserved", Path(temp), suite="compliance")

    async def test_eval_drift_and_harness_errors_retained_without_secret_text(self):
        cases = [case for case in load_cases() if case.suite == "compliance"]
        observations = [
            Observation(observed=dict(case.expected_current_behavior), raw={}) for case in cases
        ]
        observations[0] = Observation(observed={}, raw={})  # Deliberate drift, not fixture edit.
        sentinel = "SECRET_TEXT_IN_UNEXPECTED_EXCEPTION"
        observations[-1] = RuntimeError(sentinel)
        with (
            tempfile.TemporaryDirectory() as temp,
            patch("eval.run.execute_case", AsyncMock(side_effect=observations)),
        ):
            manifest = await run_engineering("injected-error-run", Path(temp), suite="compliance")
            self.assertEqual(manifest.status, "harness_error")
            self.assertEqual(manifest.counts["cases"], len(cases))
            self.assertEqual(manifest.counts["behavior_drift"], 1)
            self.assertEqual(manifest.counts["harness_errors"], 1)
            self.assertEqual(manifest.counts["current_behavior_matches"], len(cases) - 2)
            path = Path(temp) / "injected-error-run"
            artifacts = "".join(p.read_text("utf-8") for p in path.iterdir())
            self.assertNotIn(sentinel, artifacts)
            errors = [
                json.loads(line) for line in (path / "errors.jsonl").read_text("utf-8").splitlines()
            ]
            self.assertEqual(
                {error["kind"] for error in errors}, {"behavior_drift", "harness_error"}
            )
