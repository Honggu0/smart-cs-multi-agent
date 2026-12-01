# Phase 11: Pluggable semantic embedding boundary

## Source audit / previous behavior

LongTermMemory._simple_embedding used SHA256's first 8 hex digits as NumPy's global
random seed, generated random.randn(embedding_dim) in float32 and L2 normalized it.
Default dimension was 1536, configurable by constructor but unrelated to any model.
FAISS used IndexFlatIP. add_documents_batch looped over add_document, embedding one
document at a time. Queries used the same pseudo algorithm; similarity was not semantic.
save wrote a FAISS file plus a plain document-list .meta.json, without provider/model
metadata. Existing files were loaded in the constructor; load errors silently replaced
the index. No persisted index files were found in the project at audit time.

API still constructs LongTermMemory at module import after load_dotenv and adds its
three demo documents individually at lifespan startup. API, Agent prompts, TopK/TopN,
query rewrite, reranker, answer generation, session memory and tools are untouched.
The keyword fallback uses whitespace splitting and case-insensitive substring hits;
it remains byte-for-byte equivalent in its function AST. Chunking uses character
lengths, despite the legacy docstring referring to tokens; its algorithm is unchanged.

## Provider contract and architecture

```text
LongTermMemory → EmbeddingProvider (dimension / provider_name / model_name)
                ├─ embed_documents(texts) → batch vectors
                └─ embed_query(text) → query vector
             → validate numeric, finite, shape, nonzero
             → enforce L2 normalization → float32 → unchanged IndexFlatIP
```

memory/embeddings.py owns SDK details; LongTermMemory has no model SDK dependency.
DeterministicTestEmbeddingProvider is explicitly non-semantic and requires injection
or EMBEDDING_PROVIDER=deterministic_test. Its private RandomState avoids the old
global NumPy RNG mutation; it retains SHA256-seeded random generation for engineering
tests. It is not a production fallback.

SentenceTransformersEmbeddingProvider uses a configured model, CPU, local_files_only=True
and trust_remote_code=False. Document batches call encode once; queries call encode
with a one-item list under the same configuration. Both normalize explicitly; the
LongTermMemory boundary independently enforces vector contracts. Model-specific E5/BGE
instructions/prefixes are not inferred from names or added in this phase. Choose a
compatible sentence model and evaluate it in Phase 12 before making quality claims.

SDK invocation was checked against the [version-tagged 3.4.1 source](https://github.com/UKPLab/sentence-transformers/blob/v3.4.1/sentence_transformers/SentenceTransformer.py).
Optional SDK dependency is pinned separately in requirements-embedding.txt; base
requirements.txt and requirements-eval.txt remain unchanged. Transitive dependencies
are not a fully frozen deployment lockfile. No SDK/model installation was performed.

## Configuration and initialization

```text
EMBEDDING_PROVIDER=sentence_transformers
EMBEDDING_MODEL=<already provisioned local model directory or cached model ID>
```

The default provider is sentence_transformers. A missing model name, missing SDK,
uncached model, or provider failure causes an explicit error, never random-vector
fallback. The API currently constructs memory at import, so these errors can prevent
startup before lifespan; this is intentional fail-fast behavior. Provision the optional
runtime/model beforehand. The existing Dockerfile does not automatically install the
optional runtime or provision model weights; deployment packaging remains explicit.

Offline engineering mode can explicitly select deterministic_test or inject a provider.
The existing Agent regression tests already inject StaticRetriever, so they do not need
the semantic SDK, a network connection or GPU. The new tests use the real FAISS package,
test vectors and a mock SDK boundary. Mocked vectors do not demonstrate semantics.

## Index compatibility and rebuild

Metadata contains embedding_space {provider_name, model_name, dimension,
normalization=l2, index_format_version=1}, documents and the FAISS file SHA256.
Load rejects absent/legacy metadata, incompatible declared spaces, corrupt/unpaired
files, wrong index type/dimension, and document count mismatch. Runtime operations
also reject changed provider identity/dimension. A dimension-only match is insufficient.
Index dimension comes from the active provider; optional legacy embedding_dim may be
supplied only if it matches that provider. Old pseudo-space indices are not migrated
or queried by a new semantic configuration.

Rebuild is explicit and starts an empty in-memory index, without immediately changing
persisted files. Re-ingest authoritative source documents, then save:

```python
from memory.long_term import LongTermMemory

memory = LongTermMemory(index_path="./vector_store/faiss_index", rebuild=True)
memory.load_knowledge_base("./knowledge_base")
memory.save()
```

Do not rebuild from old vectors. Source texts can be re-ingested with add_documents_batch;
that operation embeds one batch and only appends documents after valid vectors are added.
Knowledge-base chunks are collected for one batch API call. The SDK internally manages
its encode batch size. No change is made to chunk boundaries or retrieval ranking logic.

When FAISS is unavailable, documents and keyword fallback remain available, and no
document embeddings are computed. The configured provider must still initialize
successfully: FAISS unavailability is not permission to substitute pseudo embeddings.
Empty-index searches retain keyword fallback without a query embedding call.

## Evaluation and smoke status

embedding-provider-before-v1 froze three engineering cases before production changes.
The unchanged fixture compares document batching, compatible round-trip, legacy metadata
rejection and model-space mismatch rejection. embedding-provider-v1 records provider_name,
model_name, dimension, normalized, document_batch_count, query_embed_count, index_dimension
and metadata_compatible, with raw metadata/norms and allowlisted environment information.
All three show intentional_behavior_change; none show unexpected_regression.

Six additional runs preserve all 112 previous observations: fault 23, session entities 15,
hydration 15, integration 9, policy 9, and Intent component 41. Historical fixture drift
from earlier phases remains recorded and is not treated as a new regression.

The manually authored, explicitly synthetic semantic_smoke.json has three documents
and three queries. It exercises the real local provider → FAISS → search path only when
opted in; it has no relevance labels and computes no quality metrics:

```powershell
./venv/Scripts/python.exe -B -m eval.semantic_smoke --model <provisioned-local-model> --output eval/runs/local-semantic-smoke-NEW.json
./venv/Scripts/python.exe -B -m unittest discover -s eval/tests -q
./venv/Scripts/python.exe -B -m eval.run --verify eval/runs/embedding-provider-v1
# Replay with a new run-id; every existing run remains immutable.
./venv/Scripts/python.exe -B -m eval.run --run-id embedding-provider-replay-NEW --fixture eval/fixtures/embedding_cases.jsonl --comparison-contract eval/contracts/embedding-provider-v1.json
```

Current environment has FAISS, but no sentence-transformers or torch; no real model
smoke ran. The default suite explicitly skips it. Semantic provider integration is
implemented, but live model quality is not benchmarked. No Recall@K, MRR, NDCG,
groundedness, answer accuracy or quality improvement is claimed.

## Remaining limits

- No formal RAG quality benchmark or semantic model comparison.
- Chinese keyword fallback remains weak; chunking remains character-based.
- No incremental re-embedding/delete/update pipeline or document deduplication; repeated
  API startup ingestion can append duplicate IDs/documents to loaded indices.
- save is not a transactional two-file commit. Checksums reject mismatched pairs, but
  there is no crash recovery, file locking, multi-process coordination or atomic update.
- provider/model names identify declared configurations, not immutable weight contents;
  changing weights at the same path/name requires manual rebuild and deployment pinning.
- CPU inference is synchronous; large corpus memory usage and request latency are unmeasured.
- Real model instruction requirements, supported languages and pooling quality need evaluation.
