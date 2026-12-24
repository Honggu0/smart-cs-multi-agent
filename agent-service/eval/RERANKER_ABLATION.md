# Reranker-only retrieval ablation

Run from the project root using the production environment:

```powershell
.\venv\Scripts\python.exe -B -m eval.retrieval.reranker_ab --run-id reranker-ab-v1
```

The runner uses configured production LLM credentials and calls the real LLM.
It copies the production `ChatOpenAI(model=MODEL_NAME, temperature=0)` constructor.
No prompt or inference parameter tuning; credentials and full environment are not saved.
SDK internal transport retries are not counted as separate logical calls.

The reviewed-Gold gate and integrity of `rag-reviewed-ab-v1` are checked first.
Only saved BGE Top5 documents are passed to the actual
`KnowledgeRAGAgent.rerank_documents(..., top_k=3)` method with its selection observer.
The agent receives a rejecting memory stub: no embeddings, search, rewrite or generation.
This runner currently requires the verified baseline's one chunk per document;
it refuses more complex chunk layouts rather than silently substitute document contents.
The production prompt truncation of each candidate to 200 characters is unchanged.

Three repetitions run all 36 queries (108 logical LLM calls). Eight unanswerable
queries are recorded separately and excluded from positive metrics.
Each raw result is flushed to disk immediately. A dependency exception stops
further calls, preserves partial evidence and yields inconclusive with no after metrics.
The Eval per-case deadline is 120 seconds; it does not change model parameters.
Run directories are exclusive; do not overwrite old versions.

Both arms use Recall/HitRate at 1 and 3, and MRR with cutoff 3.
No reconstructed Top5 ranking is scored. Multi-Gold coverage loss is recorded
even when first-Gold rank is unchanged. Every repetition, population metric
variance, validation/fallback frequency and Top1 fixes/regressions are reported.

Predeclared decision over the five mean metrics: all non-decreasing and some
increasing => helpful; all non-increasing and some decreasing => harmful;
all equal => neutral; mixed direction or incomplete experiment => inconclusive.
This is descriptive evidence on a small development set, not a significance test.
Semantic-theme/hard-negative explanations require manual corpus inspection;
the runner does not invent causal failure labels or treat nearest neighbors for
unanswerable questions as correct answers.
