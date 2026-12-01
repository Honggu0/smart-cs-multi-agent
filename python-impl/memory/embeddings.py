"""Pluggable embedding SDK boundary. Test vectors are never semantic embeddings."""

from __future__ import annotations

import hashlib
import os
from dataclasses import dataclass
from typing import Protocol

import numpy as np


class EmbeddingConfigurationError(ValueError):
    pass


class EmbeddingContractError(ValueError):
    pass


class EmbeddingProvider(Protocol):
    dimension: int
    provider_name: str
    model_name: str

    def embed_query(self, text: str) -> np.ndarray: ...

    def embed_documents(self, texts: list[str]) -> np.ndarray: ...


def normalized_vectors(vectors, *, count: int, dimension: int) -> np.ndarray:
    """Validate before float32 conversion, then enforce L2 at the retrieval boundary."""
    raw = np.asarray(vectors)
    if raw.shape != (count, dimension) or raw.dtype.kind not in "fiu":
        raise EmbeddingContractError(
            "Embedding batch must contain numeric vectors of provider dimension"
        )
    values = raw.astype(np.float64)
    if not np.isfinite(values).all():
        raise EmbeddingContractError("Embedding values must be finite")
    # Scaling before norm avoids overflow for valid large finite numeric inputs.
    scale = np.max(np.abs(values), axis=1, keepdims=True)
    if np.any(scale == 0):
        raise EmbeddingContractError("Zero vectors cannot be normalized")
    values = values / scale
    values /= np.linalg.norm(values, axis=1, keepdims=True)
    return np.ascontiguousarray(values, dtype=np.float32)


@dataclass(frozen=True)
class DeterministicTestEmbeddingProvider:
    """SHA256-seeded random vectors for tests only; no semantic capability.

    Local RandomState preserves the legacy vector algorithm without mutating NumPy's
    global RNG. This provider must be explicitly injected or explicitly configured.
    """

    dimension: int = 32
    provider_name: str = "deterministic_test"
    model_name: str = "sha256-seeded-random-v1"

    def __post_init__(self):
        if type(self.dimension) is not int or self.dimension <= 0:
            raise EmbeddingConfigurationError("Embedding dimension must be a positive integer")

    def embed_query(self, text: str) -> np.ndarray:
        seed = int(hashlib.sha256(text.encode()).hexdigest()[:8], 16)
        vector = np.random.RandomState(seed).randn(self.dimension)
        return normalized_vectors([vector], count=1, dimension=self.dimension)[0]

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)
        return np.stack([self.embed_query(text) for text in texts])


class SentenceTransformersEmbeddingProvider:
    """Real local CPU model adapter; never downloads or falls back to test vectors."""

    provider_name = "sentence_transformers"

    def __init__(self, model_name: str):
        if not isinstance(model_name, str) or not model_name.strip():
            raise EmbeddingConfigurationError("EMBEDDING_MODEL must name a provisioned local model")
        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as exc:
            raise EmbeddingConfigurationError(
                "Install requirements-embedding.txt to use sentence_transformers"
            ) from exc
        self._model = SentenceTransformer(
            model_name, device="cpu", local_files_only=True, trust_remote_code=False
        )
        self.model_name = model_name
        self.dimension = self._model.get_sentence_embedding_dimension()
        if type(self.dimension) is not int or self.dimension <= 0:
            raise EmbeddingConfigurationError("Model did not declare a valid embedding dimension")

    def embed_documents(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.empty((0, self.dimension), dtype=np.float32)
        # Query/document use the same declared encode configuration. Instruction-tuned
        # model-specific prefixes are deliberately not introduced in this phase.
        vectors = self._model.encode(
            texts, convert_to_numpy=True, normalize_embeddings=False, show_progress_bar=False
        )
        return normalized_vectors(vectors, count=len(texts), dimension=self.dimension)

    def embed_query(self, text: str) -> np.ndarray:
        return self.embed_documents([text])[0]


def configured_embedding_provider() -> EmbeddingProvider:
    name = os.getenv("EMBEDDING_PROVIDER", "sentence_transformers")
    if name == "sentence_transformers":
        return SentenceTransformersEmbeddingProvider(os.getenv("EMBEDDING_MODEL", ""))
    if name == "deterministic_test":
        return DeterministicTestEmbeddingProvider()
    raise EmbeddingConfigurationError("Unsupported EMBEDDING_PROVIDER")
