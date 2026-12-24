# Offline retrieval abstention evaluation

```powershell
.\venv\Scripts\python.exe -B -m eval.retrieval.abstention --prepare-split
.\venv\Scripts\python.exe -B -m eval.retrieval.abstention --run-id retrieval-abstention-v1
```

Split and run destinations reject overwrites. No production, Dataset or Gold files
are changed. The runner uses frozen formal BGE scores and Phase 13 production-v1
reranker outputs; no network, new embeddings, retrieval or LLM calls are permitted.

Split seed is `phase15-abstention-v1`. Sort SHA256(seed|answerable|case_id) per
answerability stratum; first half calibrates and second half evaluates. This gives
14 answerable +4 unanswerable per subset. No observed scores, categories or focus
case assignments influence the split. The manifest is frozen before scoring.

Three simple candidate signals: BGE Top1 similarity, Top1-minus-Top2 margin,
and the original BGE similarity of the production-reranked Top1 document.
Accept when signal >= threshold. These are not probabilities or sufficiency labels.
Ratio is omitted: cosine/IP ratios are less interpretable and problematic near zero.

Primary reranker repetition is the first, fixed before calibration. The other two
existing repetitions only check sensitivity to the SAME selected threshold, never
select a better repetition. They do not increase the independent query sample count.

Enumerate every calibration decision boundary, including accept-all and reject-all.
Only calibration rows enter the selector. Limit false abstention to <=5%, then
maximize unanswerable rejection; ties prefer fewer false abstentions, declared
signal order, then lower threshold. With only14 positives, <=5% means zero mistakes.
All three signal sweeps and per-signal calibration choices are retained. Do not
choose a different signal after inspecting held-out results.

Predeclared held-out development target: false abstention <=5% and unanswerable
rejection >=75%. Meeting both => simple_threshold_promising, failing either =>
simple_threshold_insufficient; unavailable class denominators => inconclusive.
"Promising" would still require independent larger validation, not production deployment.

Report false decisions, acceptance by difficulty/category/query type, and three
views of positive retrieval quality: all before gate, accepted-only, and all-positive
denominator with zero credit for abstentions. Unanswerable subtype annotations
are report-only interpretations and never inputs to splitting or calibration.

This is a development holdout within an already-inspected small synthetic set.
Related topics may cross subsets; four evaluation negatives make rejection rates
change by25 percentage points for one case. No blind/generalization claim, learned
classifier, extra answerability LLM, abstention deployment or generation evaluation.
