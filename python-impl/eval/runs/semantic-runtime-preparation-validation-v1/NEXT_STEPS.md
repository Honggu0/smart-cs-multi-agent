# Phase 12 preparation continuation

Dependency environment: `.venv-rag-runtime/Scripts/python.exe`.
CPU torch 2.14.1+cpu and sentence-transformers 3.4.1 import successfully.
FAISS 1.15.0 is read from the unchanged production venv dependency directory.
The dedicated venv also inherits base Python dependencies; it is not self-contained.
Package versions are recorded in `semantic-runtime-preparation-v1/environment.json`.
Do not commit the virtual environment binaries.

36 human review decisions are still pending. Review `eval/reviews/rag-dev-v1-review-v1/CHECKLIST.md` and manually fill `review.json`, including q005, before finalization. No Gold was changed or approved by the assistant.

No complete local embedding model was found in the project, Downloads or Hugging Face cache locations checked. Supply the complete directory or explicitly authorize a model download. Dependency downloads completed; no model was downloaded.

After the human review is complete, use the existing finalizer to create a new immutable `rag-dev-v1-reviewed`. It will refuse pending/rejected rows and existing output directories.

After providing an actual model directory, configure the following for the evaluation process only (do not edit production .env):

```powershell
$env:EMBEDDING_PROVIDER = 'sentence_transformers'
$env:EMBEDDING_MODEL = '<actual complete local model directory>'
.\.venv-rag-runtime\Scripts\python.exe -B -m eval.retrieval.runtime --run-id semantic-runtime-local-v1 --model $env:EMBEDDING_MODEL
```

Only a completed real runtime_smoke_v1 and fully reviewed Gold permit scored embedding-only A/B. All current quality metrics remain null. No Recall/MRR or answer accuracy claim was made.
