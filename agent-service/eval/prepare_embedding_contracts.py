"""Freeze reviewed provider after-contracts and unchanged historical observations."""

import json

from eval.run import ROOT, load_cases, sha256, write_json

ALLOWED = [
    "memory/long_term.py",
    "memory/embeddings.py",
    "requirements-embedding.txt",
    ".env.example",
]
PROFILES = {
    "embedding-provider-v1": ("embedding-provider-before-v1", "embedding_cases"),
    "embedding-provider-regression-v1": ("session-entities-regression-v1", "fault_cases"),
    "embedding-provider-entities-regression-v1": ("session-entities-v1", "session_entity_cases"),
    "embedding-provider-hydration-regression-v1": (
        "session-entities-hydration-regression-v1",
        "memory_hydration_cases",
    ),
    "embedding-provider-integration-regression-v1": (
        "session-entities-integration-regression-v1",
        "intent_integration_cases",
    ),
    "embedding-provider-policy-regression-v1": (
        "session-entities-policy-regression-v1",
        "supervisor_policy_cases",
    ),
    "embedding-provider-component-regression-v1": (
        "session-entities-component-regression-v1",
        "intent_contract_cases",
    ),
}


def main():
    for name, (before, fixture_name) in PROFILES.items():
        fixture = ROOT / f"eval/fixtures/{fixture_name}.jsonl"
        manifest = json.loads((ROOT / f"eval/runs/{before}/manifest.json").read_text("utf-8"))
        rows = [
            json.loads(line)
            for line in (ROOT / f"eval/runs/{before}/predictions.jsonl")
            .read_text("utf-8")
            .splitlines()
        ]
        expectations = {
            row["case_id"]: {
                "intentional": False,
                "expected_after": row["observed"],
                "rationale": "Preserve prior engineering observation with original fixtures.",
            }
            for row in rows
        }
        if name == "embedding-provider-v1":
            for case in load_cases(fixture):
                compatible = case.inputs["mode"] == "roundtrip"
                expectations[case.case_id] = {
                    "intentional": True,
                    "expected_after": {
                        **case.expected_current_behavior,
                        "provider_name": "deterministic_test",
                        "document_batch_count": 1,
                        "metadata_compatible": compatible,
                        "metadata_has_space": case.inputs["mode"] != "legacy",
                        "loaded_document_count": 3 if compatible else 0,
                        "error_type": None if compatible else "IndexCompatibilityError",
                    },
                    "rationale": "Introduce explicit provider, batch contract and reject undeclared/mismatched spaces; no quality claim.",
                }
        write_json(
            ROOT / f"eval/contracts/{name}.json",
            {
                "contract_id": name,
                "baseline_run_id": before,
                "baseline_code_sha256": manifest["code_identity"]["aggregate_sha256"],
                "fixture_sha256": sha256(fixture),
                "allowed_changed_production_files": ALLOWED,
                "expectations": expectations,
            },
        )


if __name__ == "__main__":
    main()
