# Engineering behavior evaluation

Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.
Matching the current oracle does NOT mean the behavior is correct or safe.
Case classifications describe historical baseline risks; see the explicit behavior comparison.
No model-quality metrics were measured.
Raw ticket/message IDs, timestamps and timings may vary; observations are stable.
Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.

Counts: {"KNOWN_BUG": 0, "KNOWN_RISK": 3, "REFERENCE_BEHAVIOR": 0, "behavior_drift": 0, "cases": 3, "current_behavior_matches": 3, "harness_errors": 0, "recorded_agent_errors": 0}

| case_id | Historical classification | Frozen behavior match | Change outcome |
|---|---|---|---|
| embedding.roundtrip | KNOWN_RISK | MATCH | not compared |
| embedding.legacy | KNOWN_RISK | MATCH | not compared |
| embedding.mismatch | KNOWN_RISK | MATCH | not compared |

## embedding.roundtrip

Classification: **KNOWN_RISK**. Old implementation uses pseudo vectors and accepts document-only metadata without provider identity.
Expected current behavior: `{"provider_name": "legacy_pseudo", "model_name": "sha256-seeded-random-v1", "dimension": 8, "normalized": true, "document_batch_count": 3, "query_embed_count": 1, "index_dimension": 8, "metadata_compatible": true, "metadata_has_space": false, "loaded_document_count": 3, "error_type": null}`
Observed: `{"provider_name": "legacy_pseudo", "model_name": "sha256-seeded-random-v1", "dimension": 8, "normalized": true, "document_batch_count": 3, "query_embed_count": 1, "index_dimension": 8, "metadata_compatible": true, "metadata_has_space": false, "loaded_document_count": 3, "error_type": null}`
Desired future behavior (not asserted as current correctness): Explicit test provider, batched embeddings, normalized vectors and compatible metadata only. No semantic quality claim.

## embedding.legacy

Classification: **KNOWN_RISK**. Old implementation uses pseudo vectors and accepts document-only metadata without provider identity.
Expected current behavior: `{"provider_name": "legacy_pseudo", "model_name": "sha256-seeded-random-v1", "dimension": 8, "normalized": true, "document_batch_count": 3, "query_embed_count": 1, "index_dimension": 8, "metadata_compatible": true, "metadata_has_space": false, "loaded_document_count": 3, "error_type": null}`
Observed: `{"provider_name": "legacy_pseudo", "model_name": "sha256-seeded-random-v1", "dimension": 8, "normalized": true, "document_batch_count": 3, "query_embed_count": 1, "index_dimension": 8, "metadata_compatible": true, "metadata_has_space": false, "loaded_document_count": 3, "error_type": null}`
Desired future behavior (not asserted as current correctness): Explicit test provider, batched embeddings, normalized vectors and compatible metadata only. No semantic quality claim.

## embedding.mismatch

Classification: **KNOWN_RISK**. Old implementation uses pseudo vectors and accepts document-only metadata without provider identity.
Expected current behavior: `{"provider_name": "legacy_pseudo", "model_name": "sha256-seeded-random-v1", "dimension": 8, "normalized": true, "document_batch_count": 3, "query_embed_count": 1, "index_dimension": 8, "metadata_compatible": true, "metadata_has_space": false, "loaded_document_count": 3, "error_type": null}`
Observed: `{"provider_name": "legacy_pseudo", "model_name": "sha256-seeded-random-v1", "dimension": 8, "normalized": true, "document_batch_count": 3, "query_embed_count": 1, "index_dimension": 8, "metadata_compatible": true, "metadata_has_space": false, "loaded_document_count": 3, "error_type": null}`
Desired future behavior (not asserted as current correctness): Explicit test provider, batched embeddings, normalized vectors and compatible metadata only. No semantic quality claim.
