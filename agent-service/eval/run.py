"""Run immutable, offline engineering characterizations: python -m eval.run."""

import argparse
import asyncio
import hashlib
import importlib.metadata
import json
import platform
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from eval.adapters import execute_case
from eval.metrics.behavior_diff import compare_behavior
from eval.metrics.characterization import compare_current, summarize
from eval.safety import offline_execution
from eval.schemas import Case, CaseResult, ChangeContract, Observation, RunManifest

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FIXTURES = ROOT / "eval" / "fixtures" / "fault_cases.jsonl"
PRODUCTION_DIRS = ("agents", "api", "memory", "mcp", "tracing")


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def file_identity(paths: list[Path]) -> dict[str, Any]:
    files = {p.relative_to(ROOT).as_posix(): sha256(p) for p in sorted(paths)}
    aggregate = hashlib.sha256(
        json.dumps(files, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    return {"method": "sha256_manifest", "aggregate_sha256": aggregate, "files": files}


def production_identity() -> dict[str, Any]:
    paths = [p for directory in PRODUCTION_DIRS for p in (ROOT / directory).rglob("*.py")]
    # Provisioning/startup scripts are executable production boundaries too.
    paths += list((ROOT / "scripts").rglob("*.py"))
    paths += [p for p in (ROOT / "frontend").iterdir() if p.is_file()]
    paths += [ROOT / name for name in ("requirements.txt", "Dockerfile", ".env.example")]
    if (ROOT / "requirements-embedding.txt").is_file():
        paths.append(ROOT / "requirements-embedding.txt")
    return file_identity(paths)


def harness_identity() -> dict[str, Any]:
    paths = [
        p
        for p in (ROOT / "eval").rglob("*")
        if p.is_file() and not ({"runs", "__pycache__", ".ruff_cache"} & set(p.parts))
    ]
    paths.append(ROOT / "requirements-eval.txt")
    return file_identity(paths)


def load_cases(path: Path = DEFAULT_FIXTURES) -> list[Case]:
    cases = [
        Case.model_validate_json(line)
        for line in path.read_text("utf-8").splitlines()
        if line.strip()
    ]
    if not cases:
        raise ValueError("Engineering fixtures cannot be empty")
    identifiers = [case.case_id for case in cases]
    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Duplicate case_id")
    if any(not case.expected_current_behavior for case in cases):
        raise ValueError("Each case requires a nonempty current-behavior oracle")
    return cases


def environment_snapshot() -> dict[str, Any]:
    # Explicit allowlist: no os.environ, .env, URLs, credentials, host/user names or pip config.
    packages = {
        distribution.metadata["Name"]: distribution.version
        for distribution in importlib.metadata.distributions()
        if distribution.metadata.get("Name")
    }
    return {
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "os": platform.system(),
        "os_release": platform.release(),
        "architecture": platform.machine(),
        "packages": dict(sorted(packages.items())),
        "environment_variables_captured": False,
        "dotenv_loaded": False,
        "model_provider": "FakeLLM",
        "network_policy": "blocked during case execution",
    }


async def characterize(case: Case) -> CaseResult:
    try:
        with offline_execution():
            observation = await execute_case(case)
        mismatches = compare_current(case.expected_current_behavior, observation.observed)
        return CaseResult(
            case=case,
            observation=observation,
            current_behavior_matches=not mismatches,
            mismatches=mismatches,
        )
    except Exception as exc:
        # Unexpected exceptions may contain secrets from dependencies. Persist type only.
        error = {"type": type(exc).__name__, "message": "Unexpected exception text withheld"}
        return CaseResult(
            case=case,
            observation=Observation(observed={}, raw={}),
            current_behavior_matches=False,
            mismatches=["Adapter did not complete; see harness_error"],
            harness_error=error,
        )


def load_change_contract(path: Path, cases: list[Case], fixture_path: Path = DEFAULT_FIXTURES):
    contract = ChangeContract.model_validate_json(path.read_text("utf-8"))
    baseline = ROOT / "eval" / "runs" / contract.baseline_run_id
    if verify_run(baseline):
        raise ValueError("Frozen baseline integrity verification failed")
    manifest = RunManifest.model_validate_json((baseline / "manifest.json").read_text("utf-8"))
    if manifest.code_identity["aggregate_sha256"] != contract.baseline_code_sha256:
        raise ValueError("Contract baseline code identity mismatch")
    if sha256(fixture_path) != contract.fixture_sha256:
        raise ValueError("Contract requires unchanged original fixtures")
    if manifest.fixture_identity["sha256"] != contract.fixture_sha256:
        raise ValueError("Contract fixture does not match frozen baseline")
    baseline_files = manifest.code_identity["files"]
    current_files = production_identity()["files"]
    changed = {
        name
        for name in set(baseline_files) | set(current_files)
        if baseline_files.get(name) != current_files.get(name)
    }
    if changed - set(contract.allowed_changed_production_files):
        raise ValueError("Production changes exceed the reviewed contract scope")
    predictions = {
        record["case_id"]: record["observed"]
        for record in map(
            json.loads, (baseline / "predictions.jsonl").read_text("utf-8").splitlines()
        )
    }
    frozen_cases = {case.case_id: case for case in load_cases(baseline / "cases.jsonl")}
    previous_contract_path = baseline / "comparison_contract.json"
    previous_contract = (
        ChangeContract.model_validate_json(previous_contract_path.read_text("utf-8"))
        if previous_contract_path.exists()
        else None
    )
    for case in cases:
        if case.case_id not in frozen_cases or json.dumps(
            frozen_cases[case.case_id].model_dump(), sort_keys=True
        ) != json.dumps(case.model_dump(), sort_keys=True):
            raise ValueError("Original case changed since the frozen comparison run")
        previous_oracle = dict(case.expected_current_behavior)
        if previous_contract and case.case_id in previous_contract.expectations:
            previous_oracle.update(previous_contract.expectations[case.case_id].expected_after)
        if case.case_id not in predictions or compare_current(
            previous_oracle, predictions[case.case_id]
        ):
            raise ValueError("Frozen case oracle/prediction mismatch")
    return contract, predictions


def write_json(path: Path, value: Any) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def write_jsonl(path: Path, values: list[dict[str, Any]]) -> None:
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        for value in values:
            stream.write(json.dumps(value, ensure_ascii=False) + "\n")


def report(results: list[CaseResult], scores: dict[str, Any]) -> str:
    lines = [
        "# Engineering behavior evaluation",
        "",
        "Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.",
        "Matching the current oracle does NOT mean the behavior is correct or safe.",
        "Case classifications describe historical baseline risks; see the explicit behavior comparison.",
        "No model-quality metrics were measured.",
        "Raw ticket/message IDs, timestamps and timings may vary; observations are stable.",
        "Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.",
        "",
        f"Counts: {json.dumps(scores['counts'], sort_keys=True)}",
        "",
        "| case_id | Historical classification | Frozen behavior match | Change outcome |",
        "|---|---|---|---|",
    ]
    for result in results:
        lines.append(
            f"| {result.case.case_id} | {result.case.classification} | "
            f"{'MATCH' if result.current_behavior_matches else 'DRIFT/ERROR'} | "
            f"{result.behavior_comparison['kind'] if result.behavior_comparison else 'not compared'} |"
        )
    for result in results:
        case = result.case
        lines += [
            "",
            f"## {case.case_id}",
            "",
            f"Classification: **{case.classification}**. {case.rationale}",
            f"Expected current behavior: `{json.dumps(case.expected_current_behavior)}`",
            f"Observed: `{json.dumps(result.observation.observed)}`",
            f"Desired future behavior (not asserted as current correctness): {case.desired_future_behavior}",
        ]
        if result.mismatches:
            lines.append(f"Mismatch: {result.mismatches}")
        if result.observation.errors:
            lines.append(f"Recorded agent errors: {result.observation.errors}")
        if result.behavior_comparison:
            lines.append(f"Before/after: `{json.dumps(result.behavior_comparison)}`")
    return "\n".join(lines) + "\n"


async def run_engineering(
    run_id: str,
    output_root: Path | None = None,
    fixture_path: Path = DEFAULT_FIXTURES,
    suite: str | None = None,
    comparison_contract: Path | None = None,
) -> RunManifest:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", run_id):
        raise ValueError("Invalid run_id")
    if run_id == "baseline-v1" and (suite or fixture_path.resolve() != DEFAULT_FIXTURES.resolve()):
        raise ValueError("baseline-v1 must contain all version-1 engineering cases")
    cases = load_cases(fixture_path)
    contract = None
    baseline_predictions = None
    if comparison_contract:
        contract, baseline_predictions = load_change_contract(
            comparison_contract, cases, fixture_path
        )
    if suite:
        cases = [case for case in cases if case.suite == suite]
        if not cases:
            raise ValueError("No cases selected")
    before = production_identity()
    harness = harness_identity()
    fixture_hash = sha256(fixture_path)
    directory = (output_root or ROOT / "eval" / "runs") / run_id
    directory.parent.mkdir(parents=True, exist_ok=True)
    # Atomic reservation, including incomplete runs: never reuse or overwrite.
    directory.mkdir(exist_ok=False)
    started = now()
    write_json(directory / "reservation.json", {"run_id": run_id, "started_at_utc": started})
    environment = environment_snapshot()
    config = {
        **json.loads((ROOT / "eval" / "config" / "baseline-v1.json").read_text("utf-8")),
        "mode": "engineering",
        "suite": suite or "all",
        "model": "FakeLLM",
        "checkpoint": "production MemorySaver for graph cases",
        "redis": "RecordingRedis or forced-unavailable fallback",
        "retrieval": "StaticRetriever; no quality claim",
        "external_llm_calls": 0,
        "network": "blocked",
        "fixture_version": "v1",
        "comparison_contract_sha256": sha256(comparison_contract) if comparison_contract else None,
        "oracle": "frozen baseline plus separate after-contract"
        if contract
        else "expected_current_behavior",
    }
    write_json(directory / "environment.json", environment)
    write_json(directory / "config.json", config)
    write_jsonl(directory / "cases.jsonl", [case.model_dump() for case in cases])
    if contract:
        write_json(directory / "comparison_contract.json", contract.model_dump())
    results = [await characterize(case) for case in cases]
    if contract:
        for result in results:
            result.behavior_comparison = compare_behavior(
                result,
                baseline_predictions[result.case.case_id],
                contract.expectations.get(result.case.case_id),
            )
        write_json(
            directory / "behavior_diff.json",
            {
                "baseline_run_id": contract.baseline_run_id,
                "contract_id": contract.contract_id,
                "baseline_code_sha256": contract.baseline_code_sha256,
                "cases": {result.case.case_id: result.behavior_comparison for result in results},
            },
        )
    if production_identity() != before:
        raise RuntimeError("Production source identity changed during evaluation")
    if sha256(fixture_path) != fixture_hash or harness_identity() != harness:
        raise RuntimeError("Harness or fixture changed during evaluation")
    scores = summarize(results)
    write_jsonl(
        directory / "predictions.jsonl",
        [{"case_id": result.case.case_id, **result.observation.model_dump()} for result in results],
    )
    write_jsonl(directory / "results.jsonl", [result.model_dump() for result in results])
    errors = []
    for result in results:
        errors.extend(
            {"case_id": result.case.case_id, "kind": "recorded_agent_error", **error}
            for error in result.observation.errors
        )
        if result.harness_error:
            errors.append(
                {"case_id": result.case.case_id, "kind": "harness_error", **result.harness_error}
            )
        if not result.harness_error and (
            result.mismatches
            or (
                result.behavior_comparison
                and result.behavior_comparison["kind"] == "unexpected_regression"
            )
        ):
            errors.append(
                {
                    "case_id": result.case.case_id,
                    "kind": result.behavior_comparison["kind"]
                    if result.behavior_comparison
                    else "behavior_drift",
                    "details": result.mismatches
                    + (
                        result.behavior_comparison["after_contract_mismatches"]
                        if result.behavior_comparison
                        else []
                    ),
                }
            )
    write_jsonl(directory / "errors.jsonl", errors)
    write_json(directory / "scores.json", scores)
    with (directory / "report.md").open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(report(results, scores))
    status = (
        "harness_error"
        if scores["counts"]["harness_errors"]
        else (
            "behavior_drift"
            if scores["counts"].get("unexpected_regression", scores["counts"]["behavior_drift"])
            else "completed"
        )
    )
    manifest = RunManifest(
        run_id=run_id,
        started_at_utc=started,
        completed_at_utc=now(),
        status=status,
        code_identity=before,
        harness_identity=harness,
        fixture_identity={
            "version": "v1",
            "sha256": fixture_hash,
            "provenance": "synthetic_engineering_fixture",
        },
        environment=environment,
        execution=config,
        counts=scores["counts"],
        artifact_sha256={p.name: sha256(p) for p in sorted(directory.iterdir()) if p.is_file()},
    )
    write_json(directory / "manifest.json", manifest.model_dump())
    return manifest


def verify_run(directory: Path) -> list[str]:
    manifest = RunManifest.model_validate_json((directory / "manifest.json").read_text("utf-8"))
    problems = []
    expected_files = set(manifest.artifact_sha256) | {"manifest.json"}
    actual_files = {path.name for path in directory.iterdir()}
    if actual_files != expected_files:
        problems.append("Run artifact inventory differs from manifest")
    for name, expected in manifest.artifact_sha256.items():
        if Path(name).name != name or name in {".", ".."}:
            problems.append("Invalid artifact filename")
            continue
        path = directory / name
        if not path.is_file() or sha256(path) != expected:
            problems.append(f"Artifact integrity mismatch: {name}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-id")
    parser.add_argument("--mode", choices=("engineering", "quality"), default="engineering")
    parser.add_argument(
        "--suite",
        choices=(
            "ticket",
            "compliance",
            "reranker",
            "memory",
            "intent",
            "integration",
            "policy",
            "hydration",
            "entities",
            "embedding",
        ),
    )
    parser.add_argument("--fixture", type=Path, default=DEFAULT_FIXTURES)
    parser.add_argument("--verify", type=Path)
    parser.add_argument("--comparison-contract", type=Path)
    args = parser.parse_args()
    if args.mode != "engineering":
        parser.error(
            "Real model quality evaluation is not implemented; no quality metrics available"
        )
    if args.verify:
        problems = verify_run(args.verify)
        print(
            json.dumps(
                {"artifact_integrity": "failed" if problems else "verified", "problems": problems}
            )
        )
        return int(bool(problems))
    if not args.run_id:
        parser.error("--run-id is required; use a NEW id for every run")
    try:
        manifest = asyncio.run(
            run_engineering(
                args.run_id,
                fixture_path=args.fixture,
                suite=args.suite,
                comparison_contract=args.comparison_contract,
            )
        )
    except (FileExistsError, ValueError) as exc:
        parser.error(str(exc))
    print(
        json.dumps(
            {"run_id": manifest.run_id, "status": manifest.status, "counts": manifest.counts}
        )
    )
    return int(manifest.status != "completed")


if __name__ == "__main__":
    sys.exit(main())
