import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

from eval.metrics.behavior_diff import compare_behavior
from eval.run import (
    ROOT,
    characterize,
    load_cases,
    load_change_contract,
    run_engineering,
    verify_run,
)
from eval.schemas import Observation

PROFILE = ROOT / "eval" / "contracts" / "ticket-persistence-regression-v1.json"


class BehaviorDiffTests(unittest.IsolatedAsyncioTestCase):
    async def test_eval_contract_accepts_only_declared_intentional_changes(self):
        cases = load_cases()
        contract, baseline = load_change_contract(PROFILE, cases)
        for case in cases:
            result = await characterize(case)
            expected = contract.expectations.get(case.case_id)
            comparison = compare_behavior(result, baseline[case.case_id], expected)
            with self.subTest(case_id=case.case_id):
                self.assertEqual(comparison["after_contract_mismatches"], [])
                self.assertEqual(
                    comparison["kind"],
                    "intentional_behavior_change"
                    if expected and expected.intentional
                    else "unchanged",
                )

    async def test_eval_declared_case_still_detects_wrong_status_retry_and_extra_writes(self):
        case = next(case for case in load_cases() if case.case_id == "ticket.non_json")
        contract, baseline = load_change_contract(PROFILE, [case])
        result = await characterize(case)
        for field, value in [
            ("created_count", 1),
            ("llm_call_count", 2),
            ("returned_status", "success"),
        ]:
            observed = {**result.observation.observed, field: value}
            changed = result.model_copy(
                update={"observation": Observation(observed=observed, raw={})}
            )
            with self.subTest(field=field):
                self.assertEqual(
                    compare_behavior(
                        changed, baseline[case.case_id], contract.expectations[case.case_id]
                    )["kind"],
                    "unexpected_regression",
                )

    async def test_eval_reference_field_regression_and_framework_exception_are_not_allowed(self):
        case = next(case for case in load_cases() if case.case_id == "ticket.valid_create")
        contract, baseline = load_change_contract(PROFILE, [case])
        result = await characterize(case)
        bad = result.model_copy(
            update={
                "observation": Observation(
                    observed={**result.observation.observed, "created_records": []}, raw={}
                )
            }
        )
        self.assertEqual(
            compare_behavior(bad, baseline[case.case_id], contract.expectations[case.case_id])[
                "kind"
            ],
            "unexpected_regression",
        )
        failed = result.model_copy(update={"harness_error": {"type": "RuntimeError"}})
        self.assertEqual(
            compare_behavior(failed, baseline[case.case_id], contract.expectations[case.case_id])[
                "kind"
            ],
            "unexpected_regression",
        )

    async def test_eval_comparison_run_exit_status_matches_regression_counts(self):
        with tempfile.TemporaryDirectory() as temp:
            manifest = await run_engineering("candidate", Path(temp), comparison_contract=PROFILE)
            self.assertEqual(manifest.status, "completed")
            self.assertEqual(manifest.counts["intentional_behavior_change"], 0)
            self.assertEqual(manifest.counts.get("unexpected_regression", 0), 0)
            self.assertEqual(manifest.counts["unchanged"], 23)
            self.assertEqual(verify_run(Path(temp) / "candidate"), [])
            with patch(
                "eval.run.execute_case", AsyncMock(return_value=Observation(observed={}, raw={}))
            ):
                failed = await run_engineering(
                    "bad-candidate", Path(temp), comparison_contract=PROFILE, suite="ticket"
                )
            self.assertEqual(failed.status, "behavior_drift")
            self.assertEqual(failed.counts["unexpected_regression"], 9)
