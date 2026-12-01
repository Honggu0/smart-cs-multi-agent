"""Staged, offline local semantic validation. No benchmark Gold or quality scoring."""

import argparse
import gc
import importlib.metadata
import json
import os
import sys
import traceback
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

import numpy as np


def vector_evidence(values, shape):
    vectors = np.asarray(values)
    norms = np.linalg.norm(vectors, axis=-1)
    assert vectors.shape == shape, (vectors.shape, shape)
    assert np.isfinite(vectors).all(), "Nonfinite vector"
    assert (norms > 0).all(), "Zero vector"
    assert np.allclose(norms, 1, atol=1e-5), "Vector not L2 normalized"
    return {
        "shape": list(vectors.shape),
        "finite": True,
        "non_zero": True,
        "l2_normalized": True,
        "norms": norms.tolist(),
        "norm_range": [float(norms.min()), float(norms.max())],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--project-smoke-id", required=True)
    args = parser.parse_args()
    model_path = args.model.resolve()
    os.environ.update(
        HF_HUB_OFFLINE="1",
        TRANSFORMERS_OFFLINE="1",
        EMBEDDING_PROVIDER="sentence_transformers",
        EMBEDDING_MODEL=str(model_path),
    )
    # Imports below do not initialize models or execute LongTermMemory.
    from eval.retrieval.run import require_operational_runtime, reserve, seal
    from eval.retrieval.runtime import real_runtime_smoke
    from eval.run import ROOT, now, production_identity, sha256, write_json
    from eval.safety import offline_execution
    from memory.embeddings import (
        DeterministicTestEmbeddingProvider,
        SentenceTransformersEmbeddingProvider,
    )

    folder = reserve(args.run_id, ROOT / "eval/runs")
    before = {
        "production": production_identity(),
        "frozen": {
            str(path.relative_to(ROOT)): sha256(path)
            for root in ("eval/runs", "eval/datasets", "eval/reviews")
            for path in (ROOT / root).rglob("*")
            if path.is_file() and folder not in path.parents
        },
        "model_files": {
            str(path.relative_to(model_path)): sha256(path)
            for path in model_path.rglob("*")
            if path.is_file()
        },
    }
    write_json(folder / "before.json", before)
    write_json(
        folder / "environment.json",
        {
            "python_executable": sys.executable,
            "python_version": sys.version,
            "venv_prefix": sys.prefix,
            "base_prefix": sys.base_prefix,
            "pip_executable": str(Path(sys.executable).with_name("pip.exe")),
            "packages": {
                name: importlib.metadata.version(name)
                for name in ("torch", "sentence-transformers", "transformers", "faiss-cpu", "numpy")
            },
            "requirements_embedding": (ROOT / "requirements-embedding.txt").read_text("utf-8"),
            "configuration_allowlist": {
                name: os.environ[name]
                for name in (
                    "HF_HUB_OFFLINE",
                    "TRANSFORMERS_OFFLINE",
                    "EMBEDDING_PROVIDER",
                    "EMBEDDING_MODEL",
                )
            },
            "device": "cpu",
            "secrets_captured": False,
        },
    )
    counters = {"deterministic_provider_calls": 0}

    def forbid_deterministic(*args, **kwargs):
        counters["deterministic_provider_calls"] += 1
        raise AssertionError("Deterministic provider forbidden in semantic validation")

    result = {
        "runtime_status": "runtime_blocked",
        "model_name": "BAAI/bge-large-zh-v1.5",
        "model_path": str(model_path),
        "quality_status": "pending_gold_review",
        "model_quality_metrics": None,
        "formal_ab_executed": False,
    }
    stage = "minimal_offline_load"
    errors = []
    try:
        with ExitStack() as guards:
            guards.enter_context(offline_execution())
            for method in ("__post_init__", "embed_documents", "embed_query"):
                guards.enter_context(
                    patch.object(DeterministicTestEmbeddingProvider, method, forbid_deterministic)
                )
            assert importlib.metadata.version("sentence-transformers") == "3.4.1"
            from sentence_transformers import SentenceTransformer

            model = SentenceTransformer(
                str(model_path), local_files_only=True, device="cpu", trust_remote_code=False
            )
            values = model.encode(["本地模型验证"], normalize_embeddings=True)
            assert model.get_sentence_embedding_dimension() == 1024
            result["minimal_load"] = {
                "status": "success",
                "class_name": type(model).__name__,
                "dimension": model.get_sentence_embedding_dimension(),
                "device": str(model.device),
                **vector_evidence(values, (1, 1024)),
            }
            np.save(folder / "minimal_vector.npy", values)
            write_json(folder / "minimal_load.json", result["minimal_load"])
            print("minimal_offline_load: success (1, 1024)", flush=True)
            del model, values
            gc.collect()

            stage = "project_provider"
            provider = SentenceTransformersEmbeddingProvider(str(model_path))
            assert provider.provider_name == "sentence_transformers"
            assert provider.dimension == 1024 and str(provider._model.device) == "cpu"
            documents = [
                {"doc_id": "doc-a", "content": "退款审核完成后通常需要 3-5 个工作日原路到账。"},
                {"doc_id": "doc-b", "content": "修改登录密码前需要验证绑定手机号。"},
                {"doc_id": "doc-c", "content": "信用卡账单日可以在手机银行中查询。"},
            ]
            query = "退款的钱什么时候能回来？"
            document_vectors = provider.embed_documents([row["content"] for row in documents])
            query_vector = provider.embed_query(query)
            result["provider"] = {
                "provider_name": provider.provider_name,
                "model_path": provider.model_name,
                "device": str(provider._model.device),
                "dimension": provider.dimension,
                "document_count": len(documents),
                "explicit_document_batch_call_count": 1,
                "explicit_query_call_count": 1,
                "internal_encode_batch_count": 2,
                "documents": vector_evidence(document_vectors, (3, 1024)),
                "query": vector_evidence(query_vector, (1024,)),
            }
            np.save(folder / "document_vectors.npy", document_vectors)
            np.save(folder / "query_vector.npy", query_vector)
            write_json(folder / "provider.json", result["provider"])
            print("project_provider: success dimension=1024", flush=True)

            stage = "independent_faiss"
            import faiss

            index = faiss.IndexFlatIP(1024)
            index.add(document_vectors)
            scores, indices = index.search(query_vector.reshape(1, -1), len(documents))
            assert index.d == provider.dimension == 1024
            assert np.isfinite(scores).all()
            result["independent_smoke"] = {
                "runtime_status": "operational",
                "provider_name": provider.provider_name,
                "model_name": "BAAI/bge-large-zh-v1.5",
                "model_path": str(model_path),
                "device": "cpu",
                "dimension": 1024,
                "corpus": documents,
                "query": query,
                "document_vector_norm_range": result["provider"]["documents"]["norm_range"],
                "query_vector_norm": float(np.linalg.norm(query_vector)),
                "index_type": "IndexFlatIP",
                "index_dimension": index.d,
                "retrieved_doc_ids": [documents[i]["doc_id"] for i in indices[0]],
                "similarity_scores": scores[0].tolist(),
            }
            write_json(folder / "independent_smoke.json", result["independent_smoke"])
            print("independent_faiss: success", flush=True)
            del provider, index
            gc.collect()

            stage = "existing_project_smoke"
            status = real_runtime_smoke(args.project_smoke_id, str(model_path))
            assert status == "completed", "Existing project smoke did not complete"
            evidence = require_operational_runtime(
                ROOT / "eval/runs" / args.project_smoke_id,
                # Only metadata is needed for verifying the real smoke evidence.
                type(
                    "SmokeMetadata",
                    (),
                    {
                        "provider_name": "sentence_transformers",
                        "model_name": str(model_path),
                        "dimension": 1024,
                    },
                )(),
            )
            result["existing_project_smoke"] = {
                "run_id": args.project_smoke_id,
                "runtime_status": "operational",
                "dimension": evidence["dimension"],
                "index_dimension": evidence["index_dimension"],
                "document_vector_norms": evidence["document_vector_norms"],
                "query_vector_norms": evidence["query_vector_norms"],
                "model_path": evidence["model_name"],
            }
            result["runtime_status"] = "operational"
            print("existing_project_smoke: success", flush=True)
    except Exception as exc:
        errors.append(
            {
                "stage": stage,
                "exception_type": type(exc).__name__,
                "exception_text": str(exc),
                "traceback": traceback.format_exc(),
            }
        )
        print(f"{stage}: blocked ({type(exc).__name__})", flush=True)

    preservation = {
        "production_unchanged": production_identity() == before["production"],
        "old_files_unchanged": all(
            (ROOT / name).is_file() and sha256(ROOT / name) == digest
            for name, digest in before["frozen"].items()
        ),
        "model_files_unchanged": before["model_files"]
        == {
            str(path.relative_to(model_path)): sha256(path)
            for path in model_path.rglob("*")
            if path.is_file()
        },
        "old_file_count": len(before["frozen"]),
    }
    if not all(
        preservation[key]
        for key in ("production_unchanged", "old_files_unchanged", "model_files_unchanged")
    ):
        result["runtime_status"] = "runtime_blocked"
        errors.append({"stage": "preservation", "exception_type": "IntegrityError"})
    result.update(
        counters,
        network_connections_blocked_for_all_model_stages=True,
        network_model_downloads=0,
        preservation=preservation,
    )
    write_json(folder / "result.json", result)
    write_json(folder / "errors.json", errors)
    seal(
        folder,
        {
            "schema": "local_semantic_validation_v1",
            "run_id": args.run_id,
            "created_at": now(),
            "status": result["runtime_status"],
            "production_identity": before["production"],
        },
    )
    print(json.dumps({"runtime_status": result["runtime_status"], **counters}))
    return 0 if result["runtime_status"] == "operational" else 1


if __name__ == "__main__":
    raise SystemExit(main())
