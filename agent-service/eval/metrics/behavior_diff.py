"""Compare frozen observations with a separately reviewed after-change contract."""

from typing import Any

from eval.metrics.characterization import compare_current
from eval.schemas import ActionChangeExpectation, CaseResult


def compare_behavior(
    result: CaseResult,
    baseline: dict[str, Any],
    expectation: ActionChangeExpectation | None,
) -> dict[str, Any]:
    observed = result.observation.observed
    baseline_mismatches = compare_current(baseline, observed)
    # A later phase compares with the immediately preceding frozen observations.
    # The original case oracle remains in CaseResult for historical characterization.
    oracle = dict(baseline)
    if expectation:
        oracle.update(expectation.expected_after)
    after_mismatches = compare_current(oracle, observed)
    # Every baseline field not explicitly covered by the after-contract must stay unchanged.
    preserved = {
        key: value
        for key, value in baseline.items()
        if not expectation or key not in expectation.expected_after
    }
    after_mismatches += compare_current(preserved, observed)
    if result.harness_error or after_mismatches:
        kind = "unexpected_regression"
    elif baseline_mismatches:
        kind = (
            "intentional_behavior_change"
            if expectation and expectation.intentional
            else "unexpected_regression"
        )
    else:
        kind = "unchanged"
    return {
        "kind": kind,
        "baseline_observed": baseline,
        "new_observed": observed,
        "baseline_mismatches": baseline_mismatches,
        "after_contract_mismatches": after_mismatches,
        "rationale": expectation.rationale if expectation else "Preserve frozen behavior.",
    }
