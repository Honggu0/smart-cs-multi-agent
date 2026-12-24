"""Contracts for engineering fixtures and artifacts, not model-quality claims."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class Case(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    case_id: str = Field(pattern=r"^[a-z][a-z0-9_.-]+$")
    suite: Literal[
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
    ]
    classification: Literal["KNOWN_BUG", "KNOWN_RISK", "REFERENCE_BEHAVIOR"]
    provenance: Literal["synthetic_engineering_fixture"]
    inputs: dict[str, Any]
    expected_current_behavior: dict[str, Any]
    desired_future_behavior: str = Field(min_length=1)
    rationale: str = Field(min_length=1)


class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid")

    observed: dict[str, Any]
    raw: dict[str, Any]
    errors: list[dict[str, str]] = Field(default_factory=list)


class CaseResult(BaseModel):
    case: Case
    observation: Observation
    current_behavior_matches: bool
    mismatches: list[str]
    harness_error: dict[str, str] | None = None
    behavior_comparison: dict[str, Any] | None = None


class ActionChangeExpectation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    intentional: bool
    expected_after: dict[str, Any] = Field(min_length=1)
    rationale: str = Field(min_length=1)


class ChangeContract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    contract_id: str
    baseline_run_id: str = Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$")
    baseline_code_sha256: str
    fixture_sha256: str
    allowed_changed_production_files: list[str]
    expectations: dict[str, ActionChangeExpectation]


class RunManifest(BaseModel):
    schema_version: Literal["1.0"] = "1.0"
    run_id: str
    mode: Literal["engineering"] = "engineering"
    started_at_utc: str
    completed_at_utc: str
    status: Literal["completed", "behavior_drift", "harness_error"]
    code_identity: dict[str, Any]
    harness_identity: dict[str, Any]
    fixture_identity: dict[str, Any]
    environment: dict[str, Any]
    execution: dict[str, Any]
    counts: dict[str, int]
    artifact_sha256: dict[str, str]
    model_quality_metrics: None = None
