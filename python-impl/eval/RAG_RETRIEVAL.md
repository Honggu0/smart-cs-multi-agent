# Phase 12: retrieval-only infrastructure; runtime and quality remain pending

This phase did **not** complete real semantic runtime validation or a human-reviewed
quality comparison. Production source/config/dependencies are unchanged. All new
code and data live under eval/. No dependency/model download was performed.

## Runtime evidence

Python 3.11.4 and FAISS 1.15.0 are installed; sentence-transformers and torch are not.
CPU is available. nvidia-smi reported an MX250 with 2048 MiB and driver 576.52, but
CUDA runtime usability is unverified without torch. Neither embedding environment
configuration nor .env embedding keys were present. The BGE cache directory has zero
snapshot directories and zero cached blob bytes; a directory name is not a cached model.
The probe records only embedding keys, package versions and cache inventory, never
API keys or the rest of .env.

semantic-runtime-validation-v1 records real constructor failures and separately
identified deterministic/FAISS engineering checks for dimension/index mismatch.
semantic-runtime-smoke-attempt-v1 attempted the real SentenceTransformers constructor
for BAAI/bge-large-zh-v1.5, without mocks/network, and failed explicitly before vector
generation because the SDK is absent. No semantic → FAISS pipeline executed.
Nonexistent model-path failure cannot be isolated from the absent SDK; that remains
pending. No mock/test-vector result is relabeled as a semantic run.

## Frozen candidate dataset

eval/datasets/rag-dev-v1 contains 20 documents and 36 queries, with SHA256 manifest.
These are AI-authored fictional-shop policies and candidate relevance assignments,
not real enterprise data and not human-reviewed Gold. source=synthetic_candidate,
review_status=pending_human_review, gold_status=candidate_not_gold are explicit.
Seven support categories cover refund, account, payment, delivery, ticket, invoice,
security; unanswerable queries additionally use out_of_scope. Nine query types cover
exact wording, synonyms, colloquial language, terminology, paraphrase, multi-fact,
near-duplicate policies, hard negatives and unanswerable requests. This is a small
development candidate set, deliberately not a production benchmark or rag-v1 release.

REVIEW.md presents full documents and candidate gold/query pairs. Human review must
confirm relevance completeness, answerability, ambiguities and hard negatives. One
potential annotation issue is q005: its complaint wording may imply rights not covered
by the refund timing document. That requires human resolution, not automatic relabeling.
Any corpus/query change requires a new dataset version; never overwrite the frozen set.

Quality scoring requires a separate explicit human attestation bound to version and
the exact corpus/query hashes. Even a manifest that claims human_reviewed is insufficient
without that attestation. The harness cannot authenticate a human or replace the review
process: the attestation must originate from actual human confirmation, never a model.
None has been created for rag-dev-v1. A receipt has these fields:

```text
reviewer_type=human
reviewer=<human identity>
status=approved
reviewed_at=<review time>
dataset_version=<exact version>
corpus_sha256=<exact hash>
queries_sha256=<exact hash>
```

## Metrics and controls

Recall@K = distinct retrieved relevant document IDs / all gold document IDs.
HitRate@K = fraction of answerable queries with at least one relevant ID in TopK.
MRR@5 = mean reciprocal rank of the first relevant document within Top5; missing is zero.
K values are 1/3/5. Queries without an answerable gold are excluded from these metrics
and reported separately. No abstention threshold/calibration is added, and returning
candidates on an unanswerable query is not automatically called a false positive.
Metrics are macro averages, with category/difficulty/query-type breakdowns.

Pipeline: frozen query → provider → original FAISS IndexFlatIP → raw Top5 chunks.
No Graph, query rewrite, reranker, answer generation, tools or session context runs.
The existing character chunker is used unchanged with size 512 and overlap 128.
Chunk metadata maps back to dataset doc_id. For document metrics, duplicate parent IDs
are removed in first-occurrence order after raw Top5 chunk retrieval, without backfill.
Long documents may therefore yield fewer than five unique document candidates; this
is an explicit chunking limitation. Current short candidate documents all produce one
chunk each. Raw chunk ranks and scores are always preserved independently.

Deterministic and semantic runs must use identical dataset bytes, review receipt,
chunking, TopK, normalization, index type and production code identity. Dimension can
differ as part of provider configuration and is recorded. Comparison refuses mismatched
controls or unscored runs. It saves metric deltas only after both actual scored runs.
No NDCG is computed without graded relevance. No answer/groundedness metrics are computed.

## Saved artifacts / current status

- rag-retrieval-deterministic-v1: actual deterministic synthetic baseline retrieval,
  20 indexed chunks and 36 queries; original candidates/scores/timings saved. Metrics
  are null/pending because Gold is unreviewed.
- rag-retrieval-semantic-v1: explicit runtime_blocked placeholder; no semantic output.
- rag-retrieval-comparison-v1: pending_prerequisites placeholder; no numeric comparison.
- semantic-runtime-validation-v1 and semantic-runtime-smoke-attempt-v1: failure evidence.

Each new run has retrieval_manifest.json and immutable artifact SHA256 inventory.
This protocol is separate from existing engineering manifest.json/FakeLLM runs and
uses its own verifier. Failed execution retains sanitized exception type and environment;
sealed or pre-existing directories are never reused. Each scored query would record
gold_doc_ids, retrieved_doc_ids, raw candidates/ranks/scores, first_relevant_rank,
hit_at_1/3/5 and recall. Unreviewed output keeps candidate_relevant_doc_ids and does not
compute or imply correctness. Failure causes stay needs_human_diagnosis rather than
automatically blaming embeddings. Single-run timing is development timing, not P95/P99.

## Preparation and replay

Install the optional CPU runtime in the project environment when dependency acquisition
is authorized, and prepare a complete local model directory (weights, configuration,
tokenizer and sentence-transformer modules as appropriate):

```powershell
./venv/Scripts/python.exe -m pip install -r requirements-embedding.txt
# Copy/provision authorized model files separately; these commands never download weights.
./venv/Scripts/python.exe -B -m eval.retrieval.runtime --run-id semantic-runtime-smoke-NEW --model <complete-local-model-directory>
./venv/Scripts/python.exe -B -m eval.retrieval.run --run-id rag-retrieval-deterministic-NEW --dataset eval/datasets/rag-dev-v1 --provider deterministic_test --score --human-review <human-attestation.json>
./venv/Scripts/python.exe -B -m eval.retrieval.run --run-id rag-retrieval-semantic-NEW --dataset eval/datasets/rag-dev-v1 --provider sentence_transformers --model <complete-local-model-directory> --score --human-review <same-human-attestation.json>
./venv/Scripts/python.exe -B -m eval.retrieval.run --run-id rag-retrieval-comparison-NEW --compare eval/runs/rag-retrieval-deterministic-NEW eval/runs/rag-retrieval-semantic-NEW
./venv/Scripts/python.exe -B -m eval.retrieval.run --verify eval/runs/rag-retrieval-deterministic-v1
```

All model construction and execution use local-only loading and block network calls.
New run IDs are mandatory, including after repairing missing prerequisites. Raw-only
retrieval can be run without --score/--human-review for plumbing diagnostics.

## Limits and next work

Current blockers are SDK/torch, complete local model/configuration and human Gold review.
There are no Recall, HitRate, MRR or semantic delta results to report. Dataset size is
small, single fictional retail support domain, synthetic and unreviewed; results cannot
generalize to real financial/enterprise customer support. Character chunking, no query
rewrite, no reranker and no answer evaluation are deliberate controls. Actual semantic
failure patterns and model performance remain unknown. After prerequisites and the raw
embedding comparison are complete, compare semantic retrieval vs semantic retrieval +
query rewrite, then separately add reranking.
