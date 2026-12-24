"""Offline provider/FAISS contracts; mocked SDK vectors are not semantic evidence."""

import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import numpy as np

import memory.long_term as module
from eval.metrics.behavior_diff import compare_behavior
from eval.run import ROOT, characterize, load_cases, load_change_contract
from eval.safety import offline_execution
from memory.embeddings import (
    DeterministicTestEmbeddingProvider,
    EmbeddingConfigurationError,
    EmbeddingContractError,
    SentenceTransformersEmbeddingProvider,
    configured_embedding_provider,
    normalized_vectors,
)
from memory.long_term import IndexCompatibilityError, LongTermMemory

FIXTURE = ROOT / "eval/fixtures/embedding_cases.jsonl"
CASES = load_cases(FIXTURE)
CONTRACT, BASELINE = load_change_contract(
    ROOT / "eval/contracts/ticket-persistence-ticket-mcp-embedding-provider-v1.json", CASES, FIXTURE
)


class EmbeddingTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "index"
        self.provider = DeterministicTestEmbeddingProvider(dimension=8)

    def memory(self, provider=None, **kwargs):
        return LongTermMemory(
            str(self.path), embedding_provider=provider or self.provider, **kwargs
        )

    def test_embedding_test_provider_contract_and_rng_isolation(self):
        with offline_execution():
            np.random.seed(123)
            expected_rng = np.random.RandomState(123).randn(4)
            first = self.provider.embed_query("fixture query")
            batch = self.provider.embed_documents(["fixture query", "different"])
            self.assertEqual(first.shape, (8,))
            self.assertEqual(batch.shape, (2, 8))
            self.assertTrue(np.isfinite(batch).all())
            np.testing.assert_allclose(np.linalg.norm(batch, axis=1), 1, atol=1e-6)
            np.testing.assert_array_equal(first, batch[0])
            np.testing.assert_array_equal(first, self.provider.embed_query("fixture query"))
            np.testing.assert_array_equal(np.random.randn(4), expected_rng)
            self.assertEqual(self.provider.embed_documents([]).shape, (0, 8))

    def test_embedding_configuration_explicit_test_and_no_silent_fallback(self):
        with offline_execution(), patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(EmbeddingConfigurationError):
                configured_embedding_provider()
            with patch.dict(os.environ, {"EMBEDDING_PROVIDER": "deterministic_test"}):
                self.assertEqual(
                    configured_embedding_provider().provider_name, "deterministic_test"
                )
            with patch.dict(os.environ, {"EMBEDDING_PROVIDER": "unknown"}):
                with self.assertRaises(EmbeddingConfigurationError):
                    configured_embedding_provider()
            with (
                patch.dict(os.environ, {"EMBEDDING_MODEL": "local-fixture"}),
                patch.dict(sys.modules, {"sentence_transformers": None}),
            ):
                with self.assertRaises(EmbeddingConfigurationError):
                    configured_embedding_provider()

    def test_embedding_model_constructor_failure_propagates(self):
        sdk = types.SimpleNamespace(
            SentenceTransformer=Mock(side_effect=RuntimeError("fixture missing model"))
        )
        with offline_execution(), patch.dict(sys.modules, {"sentence_transformers": sdk}):
            with self.assertRaises(RuntimeError):
                SentenceTransformersEmbeddingProvider("local-fixture")
        sdk.SentenceTransformer.assert_called_once_with(
            "local-fixture", device="cpu", local_files_only=True, trust_remote_code=False
        )

    def test_embedding_real_sdk_adapter_contract_without_model_download(self):
        old = self.memory()
        old.add_document("old pseudo-space fixture")
        old.save()
        model = Mock()
        model.get_sentence_embedding_dimension.return_value = 8
        model.encode.side_effect = lambda texts, **kwargs: np.ones((len(texts), 8)) * 4
        sdk = types.SimpleNamespace(SentenceTransformer=Mock(return_value=model))
        with offline_execution(), patch.dict(sys.modules, {"sentence_transformers": sdk}):
            provider = SentenceTransformersEmbeddingProvider("local-fixture")
            with self.assertRaises(IndexCompatibilityError):
                self.memory(provider)  # Same dimension is not the same embedding space.
            memory = self.memory(provider, rebuild=True)
            memory.add_documents_batch([{"content": "first"}, {"content": "second"}])
            memory.search("query")
        self.assertEqual(memory._index.d, 8)
        self.assertEqual(model.encode.call_count, 2)
        self.assertEqual(model.encode.call_args_list[0].args[0], ["first", "second"])
        self.assertEqual(model.encode.call_args_list[1].args[0], ["query"])
        self.assertFalse(model.encode.call_args.kwargs["normalize_embeddings"])
        np.testing.assert_allclose(
            np.linalg.norm(memory._index.reconstruct_n(0, 2), axis=1), 1, atol=1e-6
        )

    def test_embedding_batch_and_query_boundaries(self):
        memory = self.memory()
        with patch.object(
            type(self.provider),
            "embed_documents",
            autospec=True,
            side_effect=type(self.provider).embed_documents,
        ) as call:
            ids = memory.add_documents_batch([{"content": "first"}, {"content": "second"}])
            self.assertEqual(call.call_count, 1)
            self.assertEqual(call.call_args.args[1], ["first", "second"])
        with patch.object(
            type(self.provider),
            "embed_query",
            autospec=True,
            side_effect=type(self.provider).embed_query,
        ) as call:
            results = memory.search("first")
            self.assertEqual(call.call_count, 1)
        self.assertEqual(results[0]["id"], ids[0])
        self.assertEqual(memory._index.d, self.provider.dimension)

    def test_embedding_invalid_batch_never_mutates_index_or_documents(self):
        for case_id, output in [
            ("dimension", [[1.0] * 7]),
            ("count", [[1.0] * 8] * 2),
            ("nan", [[float("nan")] * 8]),
            ("inf", [[float("inf")] * 8]),
            ("bool", [[True] * 8]),
            ("string", [["1"] * 8]),
            ("zero", [[0.0] * 8]),
        ]:
            with (
                self.subTest(case_id=f"embedding.batch.{case_id}"),
                patch.object(type(self.provider), "embed_documents", return_value=output),
            ):
                memory = self.memory()
                with self.assertRaises(EmbeddingContractError):
                    memory.add_document("fixture")
                self.assertEqual(memory._documents, [])
                self.assertEqual(memory._index.ntotal, 0)

    def test_embedding_invalid_query_never_reaches_faiss(self):
        memory = self.memory()
        memory.add_document("fixture")
        for case_id, output in [
            ("dimension", [1.0] * 7),
            ("matrix", [[1.0] * 8]),
            ("nan", [float("nan")] * 8),
            ("inf", [float("inf")] * 8),
            ("bool", [True] * 8),
            ("zero", [0.0] * 8),
            ("string", ["1"] * 8),
        ]:
            with (
                self.subTest(case_id=f"embedding.query.{case_id}"),
                patch.object(type(self.provider), "embed_query", return_value=output),
                patch.object(memory._index, "search", side_effect=AssertionError("unsafe vector")),
            ):
                with self.assertRaises(EmbeddingContractError):
                    memory.search("query")

    def test_embedding_dependency_error_propagates_without_document_mutation(self):
        memory = self.memory()
        with patch.object(
            type(self.provider), "embed_documents", side_effect=RuntimeError("fixture dependency")
        ):
            with self.assertRaises(RuntimeError):
                memory.add_document("fixture")
        self.assertEqual(memory._documents, [])
        memory.add_document("fixture")
        with patch.object(
            type(self.provider), "embed_query", side_effect=RuntimeError("fixture dependency")
        ):
            with self.assertRaises(RuntimeError):
                memory.search("fixture")

    def test_embedding_declared_dimension_validated(self):
        for dimension in [0, -1, True, 8.0]:
            with self.subTest(case_id=f"embedding.provider_dimension.{dimension}"):
                with self.assertRaises(EmbeddingConfigurationError):
                    DeterministicTestEmbeddingProvider(dimension=dimension)
        with self.assertRaises(EmbeddingConfigurationError):
            self.memory(embedding_dim=7)

    def test_embedding_norm_is_enforced_even_for_large_unnormalized_vectors(self):
        vectors = normalized_vectors([[1e300] * 8], count=1, dimension=8)
        self.assertTrue(np.isfinite(vectors).all())
        np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-6)

    def test_embedding_persistence_compatibility_fields_and_legacy_rejection(self):
        memory = self.memory()
        memory.add_document("fixture")
        memory.save()
        path = self.path.with_suffix(".meta.json")
        original = json.loads(path.read_text("utf-8"))
        for key, value in [
            ("provider_name", "sentence_transformers"),
            ("model_name", "other"),
            ("dimension", 9),
            ("normalization", "none"),
            ("index_format_version", 2),
        ]:
            with self.subTest(case_id=f"embedding.metadata.{key}"):
                metadata = json.loads(json.dumps(original))
                metadata["embedding_space"][key] = value
                path.write_text(json.dumps(metadata), encoding="utf-8")
                with self.assertRaises(IndexCompatibilityError):
                    self.memory()
        path.write_text(json.dumps(memory._documents), encoding="utf-8")
        with self.assertRaises(IndexCompatibilityError):
            self.memory()

    def test_embedding_corrupt_missing_and_inconsistent_index_rejected(self):
        memory = self.memory()
        memory.add_document("fixture")
        memory.save()
        metadata_path = self.path.with_suffix(".meta.json")
        original = metadata_path.read_text("utf-8")
        for text in ["not-json", "{}", json.dumps({**json.loads(original), "documents": []})]:
            with self.subTest(case_id=f"embedding.corrupt.{text[:20]}"):
                metadata_path.write_text(text, encoding="utf-8")
                with self.assertRaises(IndexCompatibilityError):
                    self.memory()
        metadata_path.write_text(original, encoding="utf-8")
        with self.path.open("ab") as stream:
            stream.write(b"corrupt")
        with self.assertRaises(IndexCompatibilityError):
            self.memory()
        self.path.unlink()
        with self.assertRaises(IndexCompatibilityError):
            self.memory()

    def test_embedding_rebuild_requires_explicit_source_reingestion(self):
        old = self.memory()
        old.add_document("source fixture")
        old.save()
        provider = DeterministicTestEmbeddingProvider(dimension=4)
        with self.assertRaises(IndexCompatibilityError):
            self.memory(provider)
        rebuilt = self.memory(provider, rebuild=True)
        self.assertEqual(rebuilt._documents, [])
        self.assertEqual(rebuilt._index.d, 4)
        rebuilt.add_documents_batch(old._documents)
        rebuilt.save()
        self.assertEqual(
            self.memory(provider).search("source fixture")[0]["content"], "source fixture"
        )

    def test_embedding_active_provider_mutation_rejected(self):
        provider = Mock(dimension=8, provider_name="fixture", model_name="first")
        memory = self.memory(provider)
        provider.model_name = "changed"
        for operation in [
            lambda: memory.add_document("fixture"),
            lambda: memory.search("query"),
            memory.save,
        ]:
            with self.assertRaises(IndexCompatibilityError):
                operation()
        provider.embed_documents.assert_not_called()
        provider.embed_query.assert_not_called()

    def test_embedding_keyword_fallback_and_empty_index_unchanged(self):
        with patch.object(module, "faiss", None):
            memory = self.memory()
            with patch.object(
                type(self.provider), "embed_documents", side_effect=AssertionError("no FAISS")
            ):
                memory.add_documents_batch(
                    [{"content": "refund policy"}, {"content": "account guide"}]
                )
            self.assertEqual(memory.search("refund")[0]["content"], "refund policy")
            self.assertEqual(memory.search("中文问题"), [])
            memory.save()
            self.assertEqual(self.memory().search("refund")[0]["content"], "refund policy")
        with tempfile.TemporaryDirectory() as folder:
            empty = LongTermMemory(str(Path(folder) / "empty"), embedding_provider=self.provider)
            with patch.object(
                type(self.provider), "embed_query", side_effect=AssertionError("empty")
            ):
                self.assertEqual(empty.search("anything"), [])

    def test_embedding_knowledge_chunks_are_one_batch(self):
        kb = Path(self.folder.name) / "kb"
        kb.mkdir()
        (kb / "one.txt").write_text("fixture topic\n\n" * 100, encoding="utf-8")
        memory = self.memory()
        with patch.object(
            type(self.provider),
            "embed_documents",
            autospec=True,
            side_effect=type(self.provider).embed_documents,
        ) as call:
            count = memory.load_knowledge_base(str(kb))
        self.assertGreater(count, 1)
        self.assertEqual(call.call_count, 1)
        self.assertEqual(count, memory._index.ntotal)

    @unittest.skipUnless(
        os.getenv("RUN_LOCAL_SEMANTIC_SMOKE") == "1",
        "Opt-in local model smoke; no default download/model dependency",
    )
    def test_embedding_live_local_semantic_smoke(self):
        from eval.semantic_smoke import run_smoke

        with offline_execution():
            result = run_smoke(os.getenv("EMBEDDING_MODEL", ""))
        self.assertEqual(result["status"], "completed")


class EmbeddingEngineeringTests(unittest.IsolatedAsyncioTestCase):
    pass


def case_test(case):
    async def test(self):
        result = await characterize(case)
        self.assertIsNone(result.harness_error, result.model_dump())
        diff = compare_behavior(result, BASELINE[case.case_id], CONTRACT.expectations[case.case_id])
        self.assertEqual(diff["kind"], "intentional_behavior_change", diff)

    test.__doc__ = case.case_id
    return test


for case in CASES:
    setattr(EmbeddingEngineeringTests, "test_" + case.case_id.replace(".", "_"), case_test(case))
