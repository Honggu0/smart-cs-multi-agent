"""
长期记忆 — 基于向量数据库的持久化记忆
存储用户画像、历史工单、知识库文档等需要持久化的信息。
支持语义相似度检索，用于RAG知识检索Agent。
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from memory.embeddings import (
    EmbeddingConfigurationError,
    EmbeddingContractError,
    EmbeddingProvider,
    configured_embedding_provider,
    normalized_vectors,
)

try:
    import faiss
except ImportError:
    faiss = None


class IndexCompatibilityError(ValueError):
    """Rebuild from source documents; incompatible spaces must never be searched."""


class LongTermMemory:
    """
    长期记忆：基于FAISS的向量检索。

    特点：
    - 向量化存储，支持语义相似度检索
    - 持久化到磁盘，跨会话保持
    - 支持增量更新和批量导入
    - 生产环境可切换为Milvus/Pinecone

    文档分块策略：
    - 固定长度分块 (512 tokens) + 重叠窗口 (128 tokens)
    - 按段落自然分割优先
    """

    def __init__(
        self,
        index_path: str = "./vector_store/faiss_index",
        embedding_dim: int | None = None,
        *,
        embedding_provider: EmbeddingProvider | None = None,
        rebuild: bool = False,
    ):
        self.index_path = Path(index_path)
        self.embedding_provider = (
            embedding_provider
            if embedding_provider is not None
            else configured_embedding_provider()
        )
        dimension = self.embedding_provider.dimension
        if type(dimension) is not int or dimension <= 0:
            raise EmbeddingConfigurationError("Provider dimension must be a positive integer")
        if embedding_dim is not None and (
            type(embedding_dim) is not int or embedding_dim != dimension
        ):
            raise EmbeddingConfigurationError("embedding_dim must match the active provider")
        self.embedding_dim = dimension
        self._embedding_space = self._active_space()
        self._documents: list[dict[str, Any]] = []
        self._index = None
        self._init_index(rebuild=rebuild)

    def _active_space(self):
        provider = self.embedding_provider
        if not all(
            isinstance(value, str) and value.strip()
            for value in (provider.provider_name, provider.model_name)
        ):
            raise EmbeddingConfigurationError(
                "Provider and model identities must be nonblank strings"
            )
        return {
            "provider_name": provider.provider_name,
            "model_name": provider.model_name,
            "dimension": provider.dimension,
            "normalization": "l2",
            "index_format_version": 1,
        }

    def _assert_active_space(self):
        if self._active_space() != self._embedding_space:
            raise IndexCompatibilityError("Active provider changed; rebuild required")
        if self._index is not None and self._index.d != self.embedding_dim:
            raise IndexCompatibilityError("Index dimension differs from the active provider")

    def _init_index(self, *, rebuild=False):
        """初始化FAISS索引"""
        metadata_path = self.index_path.with_suffix(".meta.json")
        if not rebuild and (self.index_path.exists() or metadata_path.exists()):
            try:
                metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
                if (
                    not isinstance(metadata, dict)
                    or metadata.get("embedding_space") != self._embedding_space
                ):
                    raise IndexCompatibilityError(
                        "Embedding metadata missing or incompatible; rebuild required"
                    )
                documents = metadata["documents"]
                if not isinstance(documents, list) or not all(
                    isinstance(doc, dict) and isinstance(doc.get("content"), str)
                    for doc in documents
                ):
                    raise IndexCompatibilityError("Invalid source document metadata")
                if faiss is not None:
                    if (
                        not self.index_path.exists()
                        or metadata.get("index_sha256")
                        != hashlib.sha256(self.index_path.read_bytes()).hexdigest()
                    ):
                        raise IndexCompatibilityError(
                            "Index/metadata pair missing or inconsistent; rebuild required"
                        )
                    index = faiss.read_index(str(self.index_path))
                    if (
                        not isinstance(index, faiss.IndexFlatIP)
                        or index.d != self.embedding_dim
                        or index.ntotal != len(documents)
                    ):
                        raise IndexCompatibilityError(
                            "Index type, dimension or document count mismatch"
                        )
                    self._index = index
                self._documents = documents
                return
            except IndexCompatibilityError:
                raise
            except Exception as exc:
                raise IndexCompatibilityError(
                    "Cannot load index metadata; rebuild required"
                ) from exc
        self._index = faiss.IndexFlatIP(self.embedding_dim) if faiss is not None else None

    def add_document(self, content: str, source: str = "", metadata: dict | None = None) -> str:
        """添加文档到向量库"""
        return self.add_documents_batch(
            [{"content": content, "source": source, "metadata": metadata or {}}]
        )[0]

    def add_documents_batch(self, documents: list[dict]) -> list[str]:
        """批量添加文档"""
        self._assert_active_space()
        if not documents:
            return []
        prepared = [
            {
                "id": hashlib.md5(doc.get("content", "").encode()).hexdigest()[:12],
                "content": doc.get("content", ""),
                "source": doc.get("source", ""),
                "metadata": doc.get("metadata", {}) or {},
            }
            for doc in documents
        ]
        if self._index is not None:
            vectors = normalized_vectors(
                self.embedding_provider.embed_documents([doc["content"] for doc in prepared]),
                count=len(prepared),
                dimension=self.embedding_dim,
            )
            self._assert_active_space()
            self._index.add(vectors)
        self._documents.extend(prepared)
        return [doc["id"] for doc in prepared]

    def search(self, query: str, top_k: int = 5) -> list[dict]:
        """语义相似度检索"""
        self._assert_active_space()
        if self._index is None or not self._documents:
            return self._fallback_search(query, top_k)

        query = np.asarray(self.embedding_provider.embed_query(query))
        if query.shape != (self.embedding_dim,):
            raise EmbeddingContractError("Query vector must match provider dimension")
        query_vec = normalized_vectors(query.reshape(1, -1), count=1, dimension=self.embedding_dim)
        self._assert_active_space()
        scores, indices = self._index.search(query_vec, min(top_k, len(self._documents)))

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < 0 or idx >= len(self._documents):
                continue
            doc = self._documents[idx].copy()
            doc["score"] = float(score)
            results.append(doc)

        return results

    def _fallback_search(self, query: str, top_k: int) -> list[dict]:
        """当FAISS不可用时的关键词回退搜索"""
        scored = []
        query_terms = set(query.lower().split())

        for doc in self._documents:
            content_lower = doc["content"].lower()
            score = sum(1 for term in query_terms if term in content_lower)
            if score > 0:
                scored.append((score, doc))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [doc for _, doc in scored[:top_k]]

    def save(self):
        """持久化索引到磁盘"""
        self._assert_active_space()
        self.index_path.parent.mkdir(parents=True, exist_ok=True)

        if self._index is not None:
            faiss.write_index(self._index, str(self.index_path))

        metadata_path = self.index_path.with_suffix(".meta.json")
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "embedding_space": self._embedding_space,
                    "documents": self._documents,
                    "index_sha256": hashlib.sha256(self.index_path.read_bytes()).hexdigest()
                    if self._index is not None
                    else None,
                },
                f,
                ensure_ascii=False,
                indent=2,
            )

    def load_knowledge_base(self, kb_dir: str) -> int:
        """从目录批量加载知识库文档"""
        kb_path = Path(kb_dir)
        if not kb_path.exists():
            return 0

        documents = []
        for file_path in kb_path.glob("**/*.txt"):
            content = file_path.read_text(encoding="utf-8")
            chunks = self._chunk_text(content)
            for chunk in chunks:
                documents.append(
                    {
                        "content": chunk,
                        "source": str(file_path.name),
                        "metadata": {"file": str(file_path)},
                    }
                )
        return len(self.add_documents_batch(documents))

    @staticmethod
    def _chunk_text(text: str, chunk_size: int = 512, overlap: int = 128) -> list[str]:
        """
        文本分块：固定长度 + 重叠窗口。
        优先按段落分割，段落过长则按句子分割。
        """
        paragraphs = text.split("\n\n")
        chunks = []
        current_chunk = ""

        for para in paragraphs:
            para = para.strip()
            if not para:
                continue

            if len(current_chunk) + len(para) <= chunk_size:
                current_chunk += para + "\n\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    overlap_text = (
                        current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
                    )
                    current_chunk = overlap_text + para + "\n\n"
                else:
                    sentences = para.replace("。", "。\n").replace(".", ".\n").split("\n")
                    for sentence in sentences:
                        sentence = sentence.strip()
                        if not sentence:
                            continue
                        if len(current_chunk) + len(sentence) <= chunk_size:
                            current_chunk += sentence
                        else:
                            if current_chunk:
                                chunks.append(current_chunk.strip())
                            current_chunk = sentence

        if current_chunk.strip():
            chunks.append(current_chunk.strip())

        return chunks if chunks else [text[:chunk_size]]
