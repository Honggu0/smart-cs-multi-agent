from collections import Counter
from typing import Any

from eval.schemas import CaseResult


def compare_current(expected: dict[str, Any], observed: dict[str, Any]) -> list[str]:
    """Exact JSON types and values; False must not match 0 or the string 'false'."""
    import json

    mismatches = []
    for key, value in expected.items():
        if key not in observed:
            mismatches.append(f"Missing observation: {key}")
        elif json.dumps(value, sort_keys=True) != json.dumps(observed[key], sort_keys=True):
            mismatches.append(f"{key}: expected {value!r}, observed {observed[key]!r}")
    return mismatches


def summarize(results: list[CaseResult]) -> dict[str, Any]:
    classifications = Counter(result.case.classification for result in results)
    comparisons = Counter(
        result.behavior_comparison["kind"] for result in results if result.behavior_comparison
    )
    return {
        "metric_kind": "engineering_characterization_counts",
        "interpretation": "Matches freeze current behavior; they do not establish correctness.",
        "counts": {
            "cases": len(results),
            "current_behavior_matches": sum(r.current_behavior_matches for r in results),
            "behavior_drift": sum(
                not r.current_behavior_matches and r.harness_error is None for r in results
            ),
            "harness_errors": sum(r.harness_error is not None for r in results),
            "recorded_agent_errors": sum(len(r.observation.errors) for r in results),
            **(
                {
                    name: comparisons[name]
                    for name in (
                        "intentional_behavior_change",
                        "unexpected_regression",
                        "unchanged",
                    )
                }
                if comparisons
                else {}
            ),
            **{
                name: classifications[name]
                for name in ("KNOWN_BUG", "KNOWN_RISK", "REFERENCE_BEHAVIOR")
            },
        },
        "model_quality_metrics": None,
    }
