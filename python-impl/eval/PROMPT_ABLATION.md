# Phase 14 prompt-only runner

```powershell
.\venv\Scripts\python.exe -B -m eval.retrieval.prompt_ab --run-id reranker-prompt-ab-NEW
```

Use a new run ID. Existing artifacts are immutable. The runner performs 216 real
logical LLM calls: two prompt arms, three repetitions, 36 queries each.
Credentials are read from the existing environment/.env and never saved.

`prompt_v1` freezes the complete production two-message template. The only new
variant, `prompt_v2_specific_evidence`, replaces its system-message text with a
general evidence-priority instruction. Human text, candidate order, candidate
content truncation, index-only output request, model and temperature are fixed.
No Gold IDs, case IDs, examples keyed to benchmark cases, or hidden instructions
are inserted. Prompts and full UTF-8 template SHA256 are in `prompts.json`; actual
rendered messages and hashes are in `raw_records.jsonl`.

An Eval message adapter verifies exact production prompt equivalence, then calls
the same production reranker method/parser/validation/fallback. Neither production
code nor the Phase 13 runner is changed. The existing reviewed-Gold gate, frozen
formal BGE baseline, and Phase 13 LLM-configuration identity are mandatory.
No retrieval, embeddings, rewrite or answer generation occurs.

Calls are paired per query. Arm order reverses in the second repetition. The
entire six-arm/repetition inventory must succeed before comparative metrics are
released; partial results preserve raw evidence and yield `inconclusive`.

Five positive metrics use the same cutoff: Recall/HitRate@1/3 and MRR@3. Report
all repetitions, means and population variance, not the best repetition. The
hard-negative slice excludes unanswerable cases. Multi-Gold retention and
paired regressions are checked independently of mean first-Gold rank.

Predeclared conservative decision: v2 better requires non-decreasing overall
and hard-negative metrics, some overall gain, no paired Top1/first-Gold/Top3
coverage regression, and no increase in complete-ranking instability or
validation failures. Equality under those guards is neutral; consistent metric
loss is worse; mixed evidence, missing calls or response-model mismatch is
inconclusive. Full-ranking instability includes harmless tail reordering, so it
can prevent a "better" verdict even when positive ranking metrics improve.

Unanswerable nearest-neighbor promotions and increased empirical Top1 consensus
are reported as potential abstention risks. They are not model confidence or
answerability measurements. No threshold or refusal mechanism is added.
Token usage is measured; monetary cost and SDK transport retries are not measured.
Three calls per arm are insufficient for general determinism or significance.
