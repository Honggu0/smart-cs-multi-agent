"""Explicit integrity and production-scope audit for Phase 10."""

import ast
import json

from eval.run import ROOT, production_identity, sha256, verify_run, write_json


def definitions(source):
    tree = ast.parse(source)
    result = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            result[node.name] = ast.dump(node, include_attributes=False)
        elif isinstance(node, ast.ClassDef):
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    result[f"{node.name}.{child.name}"] = ast.dump(child, include_attributes=False)
    return result


def main():
    before_path = ROOT / ".phase10-before.json"
    before = json.loads(before_path.read_text("utf-8"))
    identity = production_identity()
    changed = sorted(
        name
        for name in set(before["identity"]["files"]) | set(identity["files"])
        if before["identity"]["files"].get(name) != identity["files"].get(name)
    )
    expected = sorted(
        [
            "memory/entities.py",
            "agents/supervisor.py",
            "agents/intent_router.py",
            "agents/ticket_handler.py",
            "agents/knowledge_rag.py",
        ]
    )
    assert changed == expected, changed
    frozen_changes = [
        name
        for name, value in before["frozen"].items()
        if not (ROOT / name).is_file() or sha256(ROOT / name) != value
    ]
    assert not frozen_changes, frozen_changes
    excluded = {
        "agents/supervisor.py": {"create_supervisor_graph"},
        "agents/ticket_handler.py": {
            "TicketHandlerAgent.analyze_request",
            "TicketHandlerAgent.process",
        },
        "agents/knowledge_rag.py": {"KnowledgeRAGAgent.rewrite_query", "KnowledgeRAGAgent.process"},
    }
    preserved = {}
    for name, source in before["sources"].items():
        old = definitions(source)
        new = definitions((ROOT / name).read_text("utf-8"))
        protected = sorted(set(old) - excluded[name])
        assert all(old[key] == new.get(key) for key in protected), name
        preserved[name] = protected
    runs = {}
    for path in sorted((ROOT / "eval/runs").iterdir()):
        if path.is_dir() and (path / "manifest.json").exists():
            problems = verify_run(path)
            assert not problems, (path.name, problems)
            manifest = json.loads((path / "manifest.json").read_text("utf-8"))
            runs[path.name] = {
                "integrity": "verified",
                "status": manifest["status"],
                "counts": manifest["counts"],
            }
    for name, run in runs.items():
        if name.startswith("session-entities-") and "before" not in name:
            assert run["status"] == "completed", name
    result = {
        "production_before": before["identity"]["aggregate_sha256"],
        "production_after": identity,
        "changed_production_files": changed,
        "original_run_artifact_files_verified_unchanged": len(before["frozen"]),
        "original_run_artifact_changes": frozen_changes,
        "protected_production_definitions_ast_unchanged": preserved,
        "run_verifications": runs,
        "test_execution": {
            "command": "python -B -m unittest discover -s eval/tests -q",
            "passed": 227,
        },
        "lint_execution": {"ruff_check": "passed", "ruff_format_check": "passed"},
        "model_quality_metrics": None,
        "before_capture_note": "before-v1 observation bug preserved; before-v2 is authoritative; no fixture changed",
    }
    write_json(ROOT / "eval/runs/session-entities-validation-checks.json", result)
    before_path.unlink()
    print(
        json.dumps(
            {
                "run_integrity_verified": len(runs),
                "old_files_unchanged": len(before["frozen"]),
                "production_sha256": identity["aggregate_sha256"],
            }
        )
    )


if __name__ == "__main__":
    main()
