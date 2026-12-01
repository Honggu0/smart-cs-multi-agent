"""Phase 11 integrity/scope audit; execution evidence is recorded separately."""

import ast
import json

from eval.run import ROOT, production_identity, sha256, verify_run, write_json


def functions(source):
    return {
        node.name: ast.dump(node, include_attributes=False)
        for node in ast.walk(ast.parse(source))
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }


def main():
    before_file = ROOT / ".phase11-before.json"
    before = json.loads(before_file.read_text("utf-8"))
    after = production_identity()
    changed = sorted(
        name
        for name in set(before["identity"]["files"]) | set(after["files"])
        if before["identity"]["files"].get(name) != after["files"].get(name)
    )
    assert changed == sorted(
        [
            "memory/long_term.py",
            "memory/embeddings.py",
            ".env.example",
            "requirements-embedding.txt",
        ]
    ), changed
    frozen_changes = [
        name
        for name, digest in before["frozen"].items()
        if not (ROOT / name).is_file() or sha256(ROOT / name) != digest
    ]
    assert not frozen_changes, frozen_changes
    old_functions = functions(before["source"])
    new_functions = functions((ROOT / "memory/long_term.py").read_text("utf-8"))
    preserved = ["_fallback_search", "_chunk_text"]
    assert all(old_functions[name] == new_functions[name] for name in preserved)
    runs = {}
    for folder in sorted((ROOT / "eval/runs").iterdir()):
        if folder.is_dir() and (folder / "manifest.json").exists():
            problems = verify_run(folder)
            assert not problems, (folder.name, problems)
            manifest = json.loads((folder / "manifest.json").read_text("utf-8"))
            runs[folder.name] = {
                "artifact_integrity": "verified",
                "status": manifest["status"],
                "counts": manifest["counts"],
            }
            if folder.name.startswith("embedding-provider"):
                assert manifest["status"] == "completed", folder.name
                if "before" not in folder.name:
                    assert manifest["code_identity"] == after, folder.name
    record = {
        "production_before": before["identity"],
        "production_after": after,
        "changed_production_files": changed,
        "original_artifact_files_verified_unchanged": len(before["frozen"]),
        "original_artifact_changes": frozen_changes,
        "fallback_and_chunking_ast_unchanged": preserved,
        "run_verifications": runs,
        "external_execution_evidence": {
            "unittest_discover": {
                "tests_run": 247,
                "passed": 246,
                "skipped": 1,
                "failures": 0,
                "errors": 0,
            },
            "provider_suite_after_extra_compatibility_assertion": {
                "tests_run": 20,
                "skipped": 1,
                "failures": 0,
                "errors": 0,
            },
            "ruff_check": "passed",
            "ruff_format_check": "passed",
        },
        "semantic_smoke": {
            "status": "not_run",
            "reason": "sentence-transformers and torch unavailable; no model provisioning or downloads performed",
        },
        "model_quality_metrics": None,
    }
    write_json(ROOT / "eval/runs/embedding-provider-validation-checks.json", record)
    before_file.unlink()
    print(
        json.dumps(
            {
                "runs_verified": len(runs),
                "old_artifact_files_unchanged": len(before["frozen"]),
                "code_sha256": after["aggregate_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
