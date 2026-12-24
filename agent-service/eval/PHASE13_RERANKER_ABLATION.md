# Phase 13 — Reranker-only Retrieval Ablation

## A. Experiment Design

正式 run：`eval/runs/reranker-ab-v2`。复用 `rag-reviewed-ab-v1/semantic_predictions.json`
中的真实 BGE Top5，调用当前 `KnowledgeRAGAgent.rerank_documents(top_k=3)`。
三轮均运行 36 条 query：28 条 answerable 用于指标，8 条 unanswerable 单独观察。
共 108 次成功逻辑调用。没有挑选最好的一轮。

请求模型为生产配置 `deepseek-chat`，temperature=0；API response model 为
`deepseek-flash`。请求别名和服务端响应身份均保留。用户明确授权向
`api.deepseek.com` 发送此合成数据后，真实外部调用成功。

## B. Frozen Variables

`rag-dev-v1-reviewed` 的 corpus、queries、Gold 和历史正式 baseline 均未改变。
直接使用已有 BGE Top5 候选及原始排名，不重新计算 document/query embeddings，
不重新加载模型或检索其他候选。保留原 IndexFlatIP、L2、TopK=5、chunk512/overlap128。
Rewrite、generation 关闭；唯一实验变量为当前 reranker OFF/ON。
Agent 使用拒绝数据访问的 memory stub，只调用生产 rerank 方法。
生产 prompt 的前200字符截断和输出校验不变。没有生产代码修改。

## C–E. BGE-only Metrics / Reranker Metrics / Delta

共同分母28，MRR共同 cutoff=3。ON 为三轮均值，每轮指标均与此相同。

| Metric | OFF | ON | Delta |
|---|---:|---:|---:|
| Recall@1 | 0.910714286 | 0.946428571 | +0.035714286 |
| Recall@3 | 1.000000000 | 1.000000000 | 0 |
| HitRate@1 | 0.928571429 | 0.964285714 | +0.035714286 |
| HitRate@3 | 1.000000000 | 1.000000000 | 0 |
| MRR@3 | 0.964285714 | 0.982142857 | +0.017857143 |

没有比较 OFF Recall@5 和生产 ON Top3 的 Recall@5。
`evaluation_reconstructed_top5=false`，未构造辅助完整排名。

## F. Repeated-run Stability

28条 answerable 中27条完整返回排名三轮一致，1条变化：q023 第一轮返回
`delivery-address,refund-cancel,delivery-track`，后两轮只返回前两篇。
合法输出可以少于三篇；Gold仍排第一。五项质量指标三轮 population variance 均为0。
Unanswerable q012的尾部排名也变化，不计入positive稳定性分母。
三轮不能证明LLM普遍确定性，temperature=0仍存在输出变化。

## G. Improved Cases

每轮均为 improved=1、unchanged=27、regressed=0、both_failed=0。
`top1_fixed_count=1`、`top1_regressed_count=0`；首个Gold排名改善1条、回归0条。
改善案例为q006，三轮一致。以上计数为每轮28条的统计，不把重复调用当独立样本。

## H. Regressed Cases

三轮均无首个Gold排名回归，无Top1回归，无Gold Top3覆盖丢失。
尾部候选变化不自动标为质量回归；完整Top3列表和覆盖字段可逐条检查。

## I. q006 Analysis

普通未使用商品、签收六天、包装完整，应对应 `refund-eligibility`。
OFF为 `delivery-damage` 第一、Gold第二；ON三轮均把Gold排第一。
原始输出三轮均为 `1,0,3`。
这是一次可观察的hard-negative排序修正；不能据此断言所有相近规则都被解决。

## J. q009 Analysis

Gold为 `refund-cancel` 和 `refund-arrival`。
OFF两个Gold分别rank1/rank3；ON三轮均为rank1/rank2，原始输出 `0,2,1`。
Gold count=2；Top1包含1个，Top3包含2个。
Recall@1=0.5、Recall@3=1.0、MRR@3=1.0，前后相同。
因此首个Gold指标标unchanged，但第二个Gold位置改善；没有multi-fact coverage loss。

## K. q033 Analysis

问题询问陌生设备背景下修改登录密码需要什么验证。
`account-password`明确要求绑定手机短信验证码；`security-lock`仅给异常登录处置。
ON仍把 `security-lock` 排第一、Gold排第二，三轮原始输出均为 `0,1,3`。
表现符合“主题相关性压过具体规则”的错误模式，但此处只作基于文档的解释假设，
不声称已测得模型内部原因。现有reranker未解决这一Top1错误。

## L. Reranker Validation/Fallback Statistics

108次成功调用中：invalid-output=0、invalid-index=0、duplicate-removal=0、fallback=0、
dependency-error=0。返回数量：106次3篇、2次2篇。
原始响应、完整prompt、executed parsed indexes、invalid tokens/indices、去重数量、
fallback和token usage见 `raw_records.jsonl`。Parsed indexes是校验后的可执行索引，
完整原始建议可从raw_output检查。

首个网络受限尝试保留在 `reranker-ab-v1`：1次逻辑调用连接失败，ON指标null，
decision=inconclusive。其endpoint记录误用了默认URL；v2已改为读取SDK实际地址。
该修正仅涉及Eval元数据，未改变生产endpoint。失败run未覆盖。

## M. Unanswerable Behavior

8条均不进入positive指标。24次unanswerable调用中有6次Top1变化：
q005和q034各三轮都把原rank2提升为rank1。
q005提升退款到账文档仍不能回答投诉责任/处置结论；q034提升支付失败文档
也不能回答保本保息承诺。近邻提升不表示回答正确。
未实现或评测abstention threshold。

## N. Limitations / Tests

仅20篇合成文档、28条positive和8条unanswerable；单一模型别名、单次时间窗口、
三次重复，不是独立大样本验证。无E2E生成准确率或显著性结论。
SDK内部transport retries未单独观测；108为逻辑调用数。生产prompt只展示文档前200字符。
Eval设置单case120秒deadline，不更改LLM推理参数。

31项工程测试全部通过（新ablation测试9项及既有reranker validation测试22项）。
Eval Ruff lint通过，两个新增Python文件formatter check通过。
完整性验证和指标独立重算见 `eval/runs/reranker-ab-verification-v1/result.json`。

## O. Decision

**reranker_helpful，限当前development benchmark。**
预先规定五项均值指标Pareto规则：全部不下降且至少一项上升才判helpful，
混合方向为inconclusive。当前Top1修正1条、回归0条，MRR@3增加0.017857，
Recall@3保留1.0，因此满足规则。改善幅度有限，不能推出生产收益或替代成本评估。

## P. Next Ablation

q033三轮均未修正，而已有候选已包含正确文档，优先做独立的reranker prompt
消融：现有prompt vs 明确区分问题背景和具体回答条件的候选prompt。
固定当前候选集、模型配置和Gold，重复三轮，同时守住现有Top1及multi-fact覆盖。
这是下一阶段建议，本轮未修改任何prompt、参数或生产实现。

## Q. Suggested Commit Message

```text
feat(eval): add reranker retrieval ablation
```
