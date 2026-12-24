"""Local model bytes bind Eval evidence; no production index metadata changes."""

import importlib.metadata
import json
import os
import platform
import sys
from pathlib import Path
from types import SimpleNamespace

from eval.retrieval.run import require_operational_runtime, verify
from eval.run import production_identity, sha256


def offline_configuration(model):
    os.environ.update(
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        EMBEDDING_PROVIDER="sentence_transformers",
        EMBEDDING_MODEL=str(Path(model).resolve()),
    )


def model_identity(model):
    path = Path(model).resolve()
    if not path.is_dir():
        raise ValueError("Complete local model directory required")
    files = {p.relative_to(path).as_posix(): sha256(p) for p in path.rglob("*") if p.is_file()}
    required = {
        "config.json",
        "modules.json",
        "config_sentence_transformers.json",
        "tokenizer.json",
    }
    if not required <= files.keys() or not (
        "pytorch_model.bin" in files or "model.safetensors" in files
    ):
        raise ValueError("Incomplete local model directory")
    return {"model_path": str(path), "model_file_sha256": files}


def verified_model_runtime(model, runtime_evidence, model_evidence):
    identity = model_identity(model)
    validation = verify(model_evidence)
    result = json.loads((model_evidence / "result.json").read_text("utf-8"))
    before = json.loads((model_evidence / "before.json").read_text("utf-8"))
    if (
        validation.get("schema") != "local_semantic_validation_v1"
        or result.get("runtime_status") != "operational"
        or validation.get("production_identity") != production_identity()
        or Path(result["model_path"]).resolve() != Path(model).resolve()
    ):
        raise ValueError("Operational local model evidence mismatch")
    expected = {Path(name).as_posix(): value for name, value in before["model_files"].items()}
    if identity["model_file_sha256"] != expected:
        raise ValueError("Local model bytes differ from validated runtime")
    dimension = result["provider"]["dimension"]
    metadata = SimpleNamespace(
        provider_name="sentence_transformers",
        model_name=str(Path(model).resolve()),
        dimension=dimension,
    )
    smoke = require_operational_runtime(runtime_evidence, metadata)
    if result["existing_project_smoke"]["run_id"] != runtime_evidence.name:
        raise ValueError("Model validation does not bind supplied smoke run")
    return {
        **identity,
        "provider_name": "sentence_transformers",
        "model_name": result["model_name"],
        "dimension": smoke["dimension"],
        "device": "cpu",
        "runtime_manifest_sha256": sha256(runtime_evidence / "retrieval_manifest.json"),
        "model_evidence_manifest_sha256": sha256(model_evidence / "retrieval_manifest.json"),
    }


def experiment_environment():
    return {
        "python_version": platform.python_version(),
        "python_executable": sys.executable,
        "packages": {
            name: importlib.metadata.version(name)
            for name in ("torch", "sentence-transformers", "transformers", "faiss-cpu", "numpy")
        },
        "secrets_captured": False,
    }
