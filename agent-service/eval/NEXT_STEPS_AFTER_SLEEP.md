# 明天需要完成的步骤

## 1. 人工审核 36 条 query

阅读 `eval/reviews/rag-dev-v1-review-v1/CHECKLIST.md`、`ASSISTED_REVIEW.md` 和 `RETRIEVAL_COMPARISON.md`，逐条填写同目录 `review.json`。

特别确认 q005 的投诉边界，以及报告列出的其他 ambiguous cases。原始检索排名与 AI 建议不是最终 Gold。

## 2. 保存 review.json

每条需明确 answerable、relevant_doc_ids、category/difficulty/query_type、reviewer_note，确认五个 `*_checked` 字段。可回答时 ID 非空，不可回答时 ID 为空。

全部有效条目最终必须 reviewed。rejected 表示需要人工修订后再审，不能发布 fully_reviewed。填写 corpus_reviewed=true、非个人信息 reviewer_identifier（例如 reviewer-01）和实际带时区 review_timestamp。

## 3–4. 一条命令：冻结 reviewed Dataset 并运行正式 A/B

在 `D:\develop\agent\smart-cs-multi-agent\python-impl` 执行：

```powershell
.\.venv-rag-runtime\Scripts\python.exe -B -m eval.retrieval.formal --run-id rag-reviewed-ab-v1 --dataset eval/datasets/rag-dev-v1-reviewed --finalize-from eval/datasets/rag-dev-v1 --review-packet eval/reviews/rag-dev-v1-review-v1/review.json
```

此命令先验证人工审核和已有本地 BGE runtime/模型哈希，然后冻结新版本，完成两组原始检索后统一计算正式指标。任何 pending、审核缺项或 runtime 不匹配都会拒绝。已有 reviewed 目录和 run 不覆盖。

如希望分开执行，冻结命令为：

```powershell
.\.venv-rag-runtime\Scripts\python.exe -B -m eval.retrieval.review --dataset eval/datasets/rag-dev-v1 --finalize eval/reviews/rag-dev-v1-review-v1/review.json --output eval/datasets/rag-dev-v1-reviewed
.\.venv-rag-runtime\Scripts\python.exe -B -m eval.retrieval.formal --run-id rag-reviewed-ab-v1 --dataset eval/datasets/rag-dev-v1-reviewed
```

重跑已有 reviewed Dataset 时省略 `--finalize-from` / `--review-packet`，并使用新的 run-id。

## 5. 查看报告

打开 `eval/runs/rag-reviewed-ab-v1/report.md`。逐 case 差异在 `case_diffs.json`，范围外 query 的原始返回及分数在 `unanswerable_behavior.json`，完整复现信息在 `experiment.json`。

人工复核 improved、both_failed、regressed 三类案例；不要用两种 embedding 的 raw score 大小直接比较质量，也不要把所有失败归因于 embedding。
