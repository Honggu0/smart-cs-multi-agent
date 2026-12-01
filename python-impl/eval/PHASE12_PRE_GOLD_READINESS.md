# Phase 12：人工 Gold 前的工程准备报告

最终状态：**ENGINEERING_READY_FOR_AB / QUALITY_AB_BLOCKED_BY_HUMAN_GOLD**。

## A. 实际完成工作

完成全部36条的两套真实 raw retrieval，每套重复两次；生成逐case人工辅助对照及machine-readable排名差异；准备人工审核冻结和一条命令正式A/B；验证指标、分组、case-level diff、范围外query记录、索引兼容性、可复现性和全量回归。未做正式质量评分。

## B. Production Changes

none。生产文件 changed=0；生产 SHA256 仍为 `22b738e0dee96a489cd170b60cd76ffc678385cc1cafe45d2cc30188e5bf268a`。没有更改 Agent、LongTermMemory、chunking、TopK、rewrite、reranker、generation 或工具链。未发现需要本轮生产修复的已复现 correctness bug。

修改/新增源码均在 eval：

- `metrics/retrieval.py`：增加分组 sample_count。
- `retrieval/run.py`：补齐每case provider/query维度/index维度/norm/runtime和完成计数；已审核但未评分的raw运行单独标raw_completed。
- `retrieval/identity.py`：本地模型字节绑定与白名单环境信息。
- `retrieval/analysis.py`：仅reviewed query的Gold排名差异、分组和unanswerable scaffold。
- `retrieval/formal.py`：正式双gate及可选人工finalization；两组raw完整完成后才统一评分。
- `retrieval/evidence.py`：无质量指标的辅助候选对照、排名差异、重复稳定性、审核文件一致性检查。
- `retrieval/prepare_raw.py`：两套真实provider各跑两次；临时索引兼容性检查。
- `retrieval/audit_preparation.py`：不可覆盖的阶段完整性审计。
- `tests/test_retrieval_ab_infrastructure.py`：10条新增测试，仅临时独立toy数据/测试替身，绝不批准真实36条Gold。

另新增两个说明文档、新辅助报告和独立run artifacts。原作者文件及许可证未修改。

## C. Raw Retrieval Runs

| Run | Provider | Docs / chunks | Query / search completion | Dimension | Quality |
|---|---|---:|---:|---:|---|
| rag-retrieval-pre-gold-deterministic-v1 | deterministic synthetic baseline | 20 / 20 | 36 / 36 | 32 | null |
| rag-retrieval-pre-gold-deterministic-repeat-v1 | deterministic synthetic baseline | 20 / 20 | 36 / 36 | 32 | null |
| rag-retrieval-pre-gold-bge-v1 | real local BGE | 20 / 20 | 36 / 36 | 1024 | null |
| rag-retrieval-pre-gold-bge-repeat-v1 | real local BGE | 20 / 20 | 36 / 36 | 1024 | null |

每次document batch=1，query embedding=36，runtime failures=0。预测记录有case/query/provider、doc IDs、rank/raw score、query维度、index维度及runtime状态；gold_doc_ids=null，没有recall/hit/reciprocal-rank字段。

语义document和query norm range均约 `[0.9999999404,1.0]`。两组使用同一FAISS版本和IndexFlatIP类型、L2、TopK=5、chunk_size=512/overlap=128、no rewrite/reranker/generation；维度随embedding模型而异。chunking沿用现有按字符长度实现，没有引入新tokenizer。单次development timings在各run的timings.json；不是production latency或P95/P99。

## D. Human Review Comparison

- `eval/reviews/rag-dev-v1-review-v1/RETRIEVAL_COMPARISON.md`：全部36条的原句、ASSISTED建议/警告、两组Top5 title/score；q005单独重点展示。
- `eval/runs/rag-retrieval-pre-gold-comparison-v1/result.json`：逐case排名变动、top1变动、Top5 overlap及辅助候选标记，model_quality_metrics=null。

36条两组排名与top1均不同；32条Top5 overlap≤2。26条符合“辅助候选提高至少两位/从Top5外进入semantic前三”的报告规则。11条属于ambiguous或likely-unanswerable的并集。这些都是辅助候选/排名观察，**不是正确率或质量提升**。

没有正例建议ID时不标“候选缺失失败”。“candidate appears in semantic TopK”仅说明未经人工确认的候选出现。q005即使返回退款计时文档，也不能证明投诉成立、责任或赔偿政策。

## E. A/B Infrastructure Readiness

已有finalizer严格校验全量唯一case、source hashes、五项确认、note、bool/ID一致性、存在的doc ID、reviewer pseudonym/time、destination不存在。审核完成才生成新版本，保留原candidate。

新的formal入口先检查人工Gold、成功semantic smoke及当前模型字节与已验证证据一致；有任一失败即拒绝。真实pending review的CLI实测输出 BLOCKED_BY_HUMAN_GOLD，没有创建reviewed Dataset或formal run。

正式路径：可选冻结 → 严格reviewed gate → deterministic raw → semantic raw → 再次检查完整性 → paired metrics → grouped report/case diff。第二组依赖失败的测试证明formal_analysis不被调用、无单边quality report。

## F. Metric Infrastructure

独立临时toy fixture验证Recall@1/3/5、HitRate@1/3/5、MRR@5；多相关doc分母、rank1/rank3、Top5外无相关、empty retrieval和unanswerable排除。所有分组显示sample_count、positive denominator和excluded count。

Case diff按Top5内first relevant rank定义：更早/首次出现=improved，更晚/消失=regressed，同一有效位置=unchanged，两组均未出现=both_failed；unanswerable另标not_applicable。不比较两种embedding的raw score大小。

Unanswerable单列nearest top1/top5和每provider的原始score及min/max/mean，不进positive分母。未实现relevance threshold或abstention指标。未来正式报告把improved/both_failed/regressed列为人工诊断队列，不自动将失败归因于embedding。

## G. Reproducibility

`eval/runs/rag-retrieval-pre-gold-experiment-v1/experiment.json`记录candidate corpus/query SHA、draft review SHA（最终review_sha=null）、两个provider身份、BGE路径及26个模型文件SHA、环境版本、固定实验参数和4个raw manifest SHA。

环境：Python3.11.4 / torch2.14.1+cpu / sentence-transformers3.4.1 / transformers4.57.6 / FAISS1.15.0；只读本地 `D:/develop/model/bge-large-zh-v1.5`。离线flags与socket连接阻断生效；semantic阶段deterministic calls=0，model downloads=0。

未来正式experiment.json还绑定fully_reviewed Dataset的corpus/query/reviews/attestation SHA以及实际raw run参数。正式run从人工审核后的query重新检索，不把本轮candidate预测直接当成已审核评分结果。

## H. Runtime Stability / Index Checks

两次deterministic和两次CPU BGE各自的36条ranking完全一致，保存的float score也完全一致，最大差值0。语义容差1e-6，deterministic容差0。这是本次运行观察，不证明所有环境或模型绝对deterministic。

实际临时索引回归均拒绝：BGE复用deterministic索引、维度不同、provider不同、model identity不同、查询前active space变化、index file SHA不符。另有临时fixture测试验证Eval模型文件SHA变化被runtime gate拒绝。

边界：生产索引的身份仍是provider/model_name/dimension和index SHA；模型字节绑定由Eval增加，未声称生产索引已有模型权重SHA防护。

## I. Tests / Integrity

最终全量unittest：279 run / 278 passed / 1 skipped / 0 failures / 0 errors。Ruff check通过，65个Python文件format check通过，runtime pip check通过。

`eval/runs/rag-pre-gold-readiness-validation-v1/result.json`：583个既有Dataset/review/run文件字节不变，26个模型文件字节不变，生产identity不变。43个工程run及18个retrieval artifacts（含本轮raw/comparison/experiment）通过完整性检查；新审计artifact另独立校验。原review.json、CHECKLIST.md、ASSISTED_REVIEW.md均保持原样。

## J–K. Gold / Formal Quality

**36 pending**；未签署reviewer，没有生成真实fully_reviewed Dataset。临时测试模拟review在TemporaryDirectory中销毁，不是人工审批。

Recall / HitRate / MRR / grouped quality / formal metric delta全部 **null / BLOCKED_BY_HUMAN_GOLD**。

## L. Remaining Human Work

只需人工确认并保存36条Gold及审核元数据，然后运行 `eval/NEXT_STEPS_AFTER_SLEEP.md` 中的一条命令完成冻结和正式A/B。不能用本辅助报告或nearest neighbor代替人工决策。

## M–N. Final Status / Suggested Commit

```text
ENGINEERING_READY_FOR_AB
QUALITY_AB_BLOCKED_BY_HUMAN_GOLD
```

建议commit：`feat(eval): prepare reproducible reviewed-gold retrieval ablation`。
