import unittest

from eval.metrics.behavior_diff import compare_behavior
from eval.run import ROOT, characterize, load_cases, load_change_contract, production_identity

CONTRACT, BASELINE = load_change_contract(
    ROOT / "eval" / "contracts" / "ticket-persistence-regression-v1.json", load_cases()
)


class CurrentBehaviorTests(unittest.IsolatedAsyncioTestCase):
    """Each named case has a separate test; known bugs must remain visibly classified."""


def test_for(case):
    async def test(self):
        before = production_identity()
        result = await characterize(case)
        self.assertIsNone(result.harness_error, result.model_dump())
        comparison = compare_behavior(
            result, BASELINE[case.case_id], CONTRACT.expectations.get(case.case_id)
        )
        self.assertNotEqual(comparison["kind"], "unexpected_regression", comparison)
        # Historical baseline mismatches survive even when this phase is unchanged.
        self.assertEqual(result.current_behavior_matches, not result.mismatches)
        self.assertEqual(before, production_identity())

    test.__doc__ = f"{case.case_id} [{case.classification}]: freeze current, not future behavior"
    return test


for fixture_case in load_cases():
    setattr(
        CurrentBehaviorTests,
        "test_" + fixture_case.case_id.replace(".", "_"),
        test_for(fixture_case),
    )
