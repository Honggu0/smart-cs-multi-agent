"""Execute two actual CPU runs per provider; candidate Gold is never scored."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

from eval.retrieval.evidence import build_comparison
from eval.retrieval.identity import (
    experiment_environment,
    model_identity,
    offline_configuration,
    verified_model_runtime,
)
from eval.retrieval.run import reserve, run_retrieval, seal
from eval.run import ROOT, now, production_identity, sha256, write_json
from eval.safety import offline_execution
from memory.embeddings import (
    DeterministicTestEmbeddingProvider,
    SentenceTransformersEmbeddingProvider,
)
from memory.long_term import IndexCompatibilityError, LongTermMemory


def index_regression(semantic):
    """Exercise actual index enforcement using only isolated temporary indices."""
    results = {}
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "index"
        baseline = DeterministicTestEmbeddingProvider()
        memory = LongTermMemory(str(path), embedding_provider=baseline)
        memory.add_document("Index compatibility engineering fixture")
        memory.save()
        for label, provider in (
            ("actual_bge_cannot_reuse_deterministic_index", semantic),
            (
                "different_dimension",
                SimpleNamespace(
                    provider_name=baseline.provider_name,
                    model_name=baseline.model_name,
                    dimension=64,
                ),
            ),
            (
                "different_provider",
                SimpleNamespace(
                    provider_name="other", model_name=baseline.model_name, dimension=32
                ),
            ),
            (
                "different_model_identity",
                SimpleNamespace(
                    provider_name=baseline.provider_name, model_name="other", dimension=32
                ),
            ),
        ):
            try:
                LongTermMemory(str(path), embedding_provider=provider)
            except IndexCompatibilityError:
                results[label] = "rejected"
            else:
                raise AssertionError(f"Incompatible index accepted: {label}")
        memory.embedding_provider = semantic
        try:
            memory.search("BGE must not query deterministic space")
        except IndexCompatibilityError:
            results["active_space_changed_before_query"] = "rejected"
        else:
            raise AssertionError("Changed query space accepted")
        with path.open("ab") as stream:
            stream.write(b"hash-mismatch-fixture")
        try:
            LongTermMemory(str(path), embedding_provider=baseline)
        except IndexCompatibilityError:
            results["index_file_hash_mismatch"] = "rejected"
        else:
            raise AssertionError("Corrupt index accepted")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", type=Path, default=Path("D:/develop/model/bge-large-zh-v1.5"))
    parser.add_argument("--prefix", default="rag-retrieval-pre-gold")
    args = parser.parse_args()
    model = args.model.resolve()
    dataset = ROOT / "eval/datasets/rag-dev-v1"
    runs = ROOT / "eval/runs"
    review = ROOT / "eval/reviews/rag-dev-v1-review-v1"
    names = [
        f"{args.prefix}-{suffix}-v1"
        for suffix in (
            "deterministic",
            "bge",
            "deterministic-repeat",
            "bge-repeat",
            "comparison",
            "experiment",
        )
    ]
    if (
        any((runs / name).exists() for name in names)
        or (review / "RETRIEVAL_COMPARISON.md").exists()
    ):
        raise FileExistsError("Output already exists; never overwrite frozen evidence")
    offline_configuration(model)
    binding = verified_model_runtime(
        model, runs / "semantic-runtime-local-bge-v1", runs / "local-bge-semantic-validation-v1"
    )
    identity = production_identity()
    manifests = {}
    with offline_execution():
        deterministic = DeterministicTestEmbeddingProvider()
        for index in (0, 2):
            manifests[names[index]] = run_retrieval(names[index], dataset, deterministic)
            print(f"{names[index]}: raw 36 queries completed; quality metrics null", flush=True)
        semantic = SentenceTransformersEmbeddingProvider(str(model))
        index_checks = index_regression(semantic)
        forbidden = {"deterministic_calls_during_semantic": 0}

        def no_fallback(*args, **kwargs):
            forbidden["deterministic_calls_during_semantic"] += 1
            raise AssertionError("Deterministic fallback forbidden in semantic runs")

        with (
            patch.object(DeterministicTestEmbeddingProvider, "__post_init__", no_fallback),
            patch.object(DeterministicTestEmbeddingProvider, "embed_documents", no_fallback),
            patch.object(DeterministicTestEmbeddingProvider, "embed_query", no_fallback),
        ):
            for index in (1, 3):
                manifests[names[index]] = run_retrieval(names[index], dataset, semantic)
                print(
                    f"{names[index]}: actual BGE raw queries completed; quality metrics null",
                    flush=True,
                )
    if (
        model_identity(model) != {key: binding[key] for key in ("model_path", "model_file_sha256")}
        or production_identity() != identity
    ):
        raise ValueError("Model/production changed during raw experiment")
    stable = build_comparison(
        names[4],
        dataset,
        runs / names[0],
        runs / names[1],
        repeat_left=runs / names[2],
        repeat_right=runs / names[3],
        review_folder=review,
    )
    folder = reserve(names[5], runs)
    write_json(
        folder / "experiment.json",
        {
            "schema": "pre_gold_embedding_experiment_v1",
            "dataset_identity": manifests[names[0]]["dataset_identity"],
            "draft_review_sha256": sha256(review / "review.json"),
            "gold_status": "36_pending_not_gold",
            "review_sha256": None,
            "semantic_provider": binding,
            "deterministic_provider": {
                key: manifests[names[0]][key]
                for key in ("provider_name", "model_name", "dimension", "label")
            },
            "environment": experiment_environment(),
            "experiment_controls": manifests[names[0]]["experiment_controls"],
            "raw_run_manifests_sha256": {
                name: sha256(runs / name / "retrieval_manifest.json") for name in names[:4]
            },
            "stability": stable,
            "index_compatibility_regression": index_checks,
            **forbidden,
            "network_model_downloads": 0,
            "network_connections_blocked": True,
            "model_quality_metrics": None,
            "final_status": ["ENGINEERING_READY_FOR_AB", "QUALITY_AB_BLOCKED_BY_HUMAN_GOLD"],
        },
    )
    seal(
        folder,
        {
            "schema": "pre_gold_experiment_v1",
            "run_id": names[5],
            "created_at": now(),
            "status": "raw_evidence_completed",
            "production_identity": identity,
        },
    )
    print(json.dumps(stable), flush=True)


if __name__ == "__main__":
    main()
