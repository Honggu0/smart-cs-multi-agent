# Phase 15 — Retrieval Abstention Gate Evaluation

## A. Split Design

固定 development split：calibration 14 answerable +4 unanswerable，evaluation 14+4。
先冻结 `eval/splits/abstention-dev-v1/manifest.json` 和 `split.json`，再运行评测。
种子 `phase15-abstention-v1`；按 answerable 分层，用 SHA256(seed|label|case_id)
排序，各层前一半用于calibration。没有按分数或结果挑选split，也未重换split。

这是已在前序阶段查看过的development set内部holdout，不是盲测或独立业务测试。
两组全部case ID可在split文件检查；只有calibration行传给阈值选择函数。

## B. Candidate Signals

只评估三个一维信号：

1. BGE `top1_score`。
2. BGE `top1_top2_margin`。
3. 生产reranker Top1文档对应的原始BGE similarity。

全部来自冻结的 `rag-reviewed-ab-v1` BGE分数和 `reranker-ab-v2` 生产prompt_v1结果。
预先指定第一轮为主结果，另两轮仅作同一阈值敏感性检查。
没有新的LLM、embedding或检索调用，没有ratio、分类器或额外answerability模型。
生产、Dataset、Gold、query、chunking、Top5、Top3及prompt均未修改。

## C. Calibration Sweep

完整60个阈值点见 `eval/runs/retrieval-abstention-v2/threshold_sweep.json`
和同目录 `report.md`，包含accept-all/reject-all端点。
约束为false abstention <=5%；14条正例意味着必须零误拒。
在可行点中最大化unanswerable rejection，平局按误拒数、预定signal顺序及低阈值处理。

| Signal | Calibration selected threshold | Positive acceptance | Negative rejection | FA | False accept |
|---|---:|---:|---:|---:|---:|
| top1_score | 0.545205295085907 | 1.0 | 0.5 | 0/14 | 2/4 |
| top1_top2_margin | 0.0051033496856689444 | 1.0 | 0.0 | 0/14 | 4/4 |
| reranked_top1_original_similarity | 0.545205295085907 | 1.0 | 0.5 | 0/14 | 2/4 |

没有用evaluation结果重新选择signal或threshold，也没有选择重复运行中最好的一轮。

## D. Selected Threshold

```text
accept iff BGE top1_score >= 0.545205295085907
```

仅在Eval应用。其余signal只保留calibration结果，不根据held-out表现更换方案。

## E. Held-out Evaluation

| Metric | Result |
|---|---:|
| Answerable acceptance rate | 14/14 = 1.0 |
| Unanswerable rejection rate | 1/4 = 0.25 |
| False abstention rate | 0/14 = 0.0 |
| False acceptance rate | 3/4 = 0.75 |
| Balanced accuracy | 0.625 |

预先目标是false abstention <=5%且unanswerable rejection >=75%。后者未达到。
同一阈值应用于另两轮已有reranker结果，held-out gate指标完全一致；
这不是新增独立query样本，也不是重新校准。

## F. False Abstentions

Held-out无误拒。接受easy 3/3、medium 5/5、hard 6/6；
category/query_type接受率及样本量详见result.json中的evaluation_quality。

## G. False Acceptances

| Case | Top1 score | Diagnostic type | Gate |
|---|---:|---|---|
| q012 | 0.567172289 | policy-gap | accepted |
| q026 | 0.646505952 | requires-live-business-data | accepted |
| q035 | 0.548007965 | requires-live-business-data | accepted |

按冻结人工Gold，这三条都不可由当前静态corpus充分回答。
类型为报告诊断注释，不修改原category或Gold，不参与split、signal或阈值选择。

## H. q005 Analysis

q005位于calibration，不能算成held-out结果。
问题涉及退款尚未审核通过时能否按到账超时投诉；Top1 score=0.620616138，
reranker Top1原始score=0.611781895，均表现为强主题相关，所选gate仍放行。

在已记录的calibration sweep中，能够拒绝q005的下一阈值0.636069655418396
会误拒3/14条正例（21.43%），虽negative rejection达到100%，但违反5%上限。
没有把这个更高balanced accuracy的点包装成成功或用于正式held-out选择。
相似度在这里不足以判断投诉问题所需的证据是否完整。

## I. q034 / q035 / q036 Analysis

| Case | Split | Type | Top1 score | Gate |
|---|---|---|---:|---|
| q034 比特币提现 | calibration | out-of-scope | 0.506656766 | rejected |
| q035 真实订单实际退了多少钱 | evaluation | requires-live-business-data | 0.548007965 | accepted |
| q036 明天某股票会涨多少 | evaluation | out-of-scope | 0.292334229 | rejected |

q034和q036可作为语义距离较远的例子，但q034不进入held-out统计。
q035与退款政策主题相近，实际金额需要真实业务数据；静态近邻分数不能提供该事实。
Held-out分类型结果：out-of-scope拒绝1/1，policy-gap拒绝0/1，
requires-live-business-data拒绝0/2。样本极少，不作总体能力推断。

## J. Retrieval Quality After Gate

| Held-out positive quality | Before gate | Accepted-only | All-positive denominator, abstentions=0 credit |
|---|---:|---:|---:|
| Recall@1 | 0.928571429 | 0.928571429 | 0.928571429 |
| Recall@3 | 1.000000000 | 1.000000000 | 1.000000000 |
| MRR@3 | 0.964285714 | 0.964285714 | 0.964285714 |

所有14条正例都接受，没有通过只保留容易问题来美化accepted-only指标。
这是held-out子集指标，不直接与前序全28条正例指标比较为性能变化。

## K. Limitations / Engineering Verification

只有4条evaluation反例，一个case改变拒答率25个百分点。
分层仅按answerability，相关主题/近重复可能跨子集；前序已查看过数据，存在development bias。
阈值只对当前模型、corpus和score空间有意义，不是可迁移概率或授权规则。
没有评测生成答案、tool执行、金融承诺或任何业务副作用。

首次run `retrieval-abstention-v1` 中q035被报告注释错误地归为out-of-scope。
先增加失败测试，再只修Eval诊断标签优先级，产生独立run v2；
原run保留，split、60个sweep点、阈值、主指标和敏感性结果逐项相同。
原Dataset的category仍保留，不自动修改人工Gold。

41项相关测试通过，Eval Ruff lint和两个新增Python文件formatter check通过。
43个工程run、27个检索artifact通过完整性核验；生产SHA256不变。
独立重算记录：`eval/runs/retrieval-abstention-verification-v1/result.json`。

## L. Decision

**simple_threshold_insufficient**。

所选方案守住正例接受率，但held-out只拒绝25%的反例，false acceptance达75%。
本实验支持“简单相似度可识别部分语义距离”，不支持“它足以识别证据充分性或实时业务数据需求”。
不声称所有可能的复杂模型都无效，也不声称abstention已解决。

## M. Production Recommendation

不把0.545205阈值加入Agent，不修改生产逻辑。
检索相似不等于具备回答所需证据，更不等于取得工具/业务操作授权。

## N. Next Step

扩充独立人工审核的policy-gap、out-of-scope、requires-live-business-data样本，
在看结果前定义新的calibration/evaluation版本。
后续分别评估证据充分性和业务数据需求边界，不继续在这36条数据上调漂亮阈值。
工具必需请求最终需要真实Tool/DB结果；本轮不实现新分类器、LLM或工具流程。

## O. Suggested Commit Message

```text
feat(eval): add retrieval abstention evaluation
```
