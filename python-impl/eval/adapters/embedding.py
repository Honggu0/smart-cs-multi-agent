"""Actual FAISS/provider boundary observations with synthetic documents."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import memory.long_term as module
from eval.schemas import Observation

DOCS = [
    {"content": "synthetic refund policy", "source": "fixture"},
    {"content": "synthetic account guide", "source": "fixture"},
    {"content": "synthetic product terms", "source": "fixture"},
]


async def execute(case):
    mode = case.inputs["mode"]
    current = hasattr(module.LongTermMemory, "_simple_embedding")
    document_calls, query_calls = [], []
    with TemporaryDirectory() as folder:
        path = Path(folder) / "index"
        if current:
            memory = module.LongTermMemory(str(path), embedding_dim=8)
            original = memory._simple_embedding

            def observed_embedding(text):
                document_calls.append(text)
                return original(text)

            with patch.object(memory, "_simple_embedding", observed_embedding):
                memory.add_documents_batch(DOCS)
            with patch.object(memory, "_simple_embedding", wraps=original) as query:
                memory.search("synthetic refund policy")
                query_calls.extend(query.call_args_list)
            provider_name, model_name = "legacy_pseudo", "sha256-seeded-random-v1"
        else:
            from memory.embeddings import DeterministicTestEmbeddingProvider

            provider = DeterministicTestEmbeddingProvider(dimension=8)
            memory = module.LongTermMemory(str(path), embedding_provider=provider)
            with patch.object(
                type(provider),
                "embed_documents",
                autospec=True,
                side_effect=type(provider).embed_documents,
            ) as docs:
                memory.add_documents_batch(DOCS)
                document_calls.extend(docs.call_args_list)
            with patch.object(
                type(provider), "embed_query", autospec=True, side_effect=type(provider).embed_query
            ) as query:
                memory.search("synthetic refund policy")
                query_calls.extend(query.call_args_list)
            provider_name, model_name = provider.provider_name, provider.model_name
        memory.save()
        if mode == "legacy":
            path.with_suffix(".meta.json").write_text(
                json.dumps(memory._documents), encoding="utf-8"
            )
        error_type = None
        loaded = None
        try:
            if current:
                loaded = module.LongTermMemory(str(path), embedding_dim=8)
            else:
                provider = DeterministicTestEmbeddingProvider(
                    dimension=8, model_name="other-test-space" if mode == "mismatch" else model_name
                )
                loaded = module.LongTermMemory(str(path), embedding_provider=provider)
        except module.IndexCompatibilityError as exc:
            error_type = type(exc).__name__
        vectors = memory._index.reconstruct_n(0, len(DOCS))
        metadata = json.loads(path.with_suffix(".meta.json").read_text("utf-8"))
        return Observation(
            observed={
                "provider_name": provider_name,
                "model_name": model_name,
                "dimension": memory.embedding_dim,
                "normalized": bool(np.allclose(np.linalg.norm(vectors, axis=1), 1)),
                "document_batch_count": len(document_calls),
                "query_embed_count": len(query_calls),
                "index_dimension": memory._index.d,
                "metadata_compatible": loaded is not None,
                "metadata_has_space": isinstance(metadata, dict) and "embedding_space" in metadata,
                "loaded_document_count": len(loaded._documents) if loaded else 0,
                "error_type": error_type,
            },
            raw={
                "documents": DOCS,
                "metadata": metadata,
                "vector_norms": np.linalg.norm(vectors, axis=1).tolist(),
                "live_semantic_model_used": False,
            },
        )
