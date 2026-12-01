# Phase 14 — Reranker Prompt Ablation

## A. Prompt Definitions

冻结文本与SHA256见 `eval/runs/reranker-prompt-ab-v1/prompts.json`。
SHA以UTF-8 canonical role/content JSON序列化的完整两消息模板计算；
每次实际渲染的完整消息及其SHA另存于 `raw_records.jsonl`。

`prompt_v1` system：`你是一个文档相关性排序专家。`

`prompt_v2_specific_evidence` system（唯一新版本）：

```text
你是一个文档相关性排序专家。
按文档是否直接支持回答用户的具体问题排序。区分背景/场景相关、直接回答证据、辅助上下文和误导性近邻。优先级：直接回答证据 > 回答多个部分所必需的联合证据 > 有用上下文 > 仅主题相似。优先选择包含所问具体事实、规则、条件、要求、权限、禁止事项或操作步骤的文档；不要仅因文档匹配背景、实体或主题就将其排在直接回答所问条件的文档之前。多部分问题应保留回答各部分所需的文档。只返回候选索引，不输出解释。
```

两组human模板完全相同，与现有生产方法逐字核验：

```text
用户查询: {query}

候选文档:
{doc_summaries}

请返回最相关的{top_k}个文档的索引号，用逗号分隔，如: 0,2,4
```

| Variant | Full template SHA256 |
|---|---|
| prompt_v1 | 0340d7d0ff645d46ac4611874b8a5853d99d5d695b3f20d910d17d1f5fa2d955 |
| prompt_v2_specific_evidence | 82077ece6d04e90923d9acb513882291724c7fc43139891cd9b82b9af7c72ac2 |

Prompt没有case ID、doc ID、Gold、针对特定query的分支或示例，不要求解释/思维链。

## B. Frozen Variables

生产修改0。仅新增Eval runner、测试和说明。
Dataset/Gold、BGE raw Top5及顺序、候选内容前200字符、chunking、TopK、
parser/validation/fallback、输出最多Top3和模型参数均不变。
没有重新embedding、检索、rewrite或generation。
仍调用现有生产 `rerank_documents()`；Eval adapter只替换system消息。

请求为 `deepseek-chat`，temperature=0；两组全部响应模型均为 `deepseek-flash`。
配置与Phase13一致。每组对相同36条query重复三次，共216次成功逻辑调用。
按query配对，第二轮反转组调用顺序。不是挑选最好轮次。

## C–E. Baseline Prompt Metrics / New Prompt Metrics / Delta

共同正例分母28，8条unanswerable排除。下表为三轮均值，各轮都等于该均值。

| Metric | V1 | V2 | Delta |
|---|---:|---:|---:|
| Recall@1 | 0.946428571 | 0.982142857 | +0.035714286 |
| Recall@3 | 1.000000000 | 1.000000000 | 0 |
| HitRate@1 | 0.964285714 | 1.000000000 | +0.035714286 |
| HitRate@3 | 1.000000000 | 1.000000000 | 0 |
| MRR@3 | 0.982142857 | 1.000000000 | +0.017857143 |

两组五项指标三轮population variance均为0。
V1本轮重跑均值与Phase13相同；历史baseline未改写。
V2 Recall@1小于1源于q009的双Gold：Top1只能包含一个，不能误读成Top1未命中。

## F. Hard-negative Slice

`query_type=hard_negative` 中5条answerable；该类型另有1条unanswerable被排除。

| Metric | V1 mean | V2 mean | Delta |
|---|---:|---:|---:|
| Recall@1 | 0.8 | 1.0 | +0.2 |
| HitRate@1 | 0.8 | 1.0 | +0.2 |
| MRR@3 | 0.9 | 1.0 | +0.1 |

该slice每轮相同，三项方差均为0。

## G. q006

V1/V2三轮均把 `refund-eligibility` 排第一。既有修正保留。
V2尾部文档顺序变化，但不影响单Gold排名/覆盖。

## H. q009

两组各三轮均把 `refund-cancel`、`refund-arrival` 排第一、第二。
Gold count=2，Gold in Top1=1、Gold in Top3=2；Recall@1=0.5、Recall@3=1。
没有多事实覆盖损失。

## I. q033

V1三轮为 `security-lock,account-password,security-otp`；
V2三轮为 `account-password,security-lock,security-otp`。
Gold从rank2升到rank1，原始索引从 `0,1,3` 变为 `1,0,3`。
符合通用证据优先指令的目标，但不据此推断模型内部原因。

## J. Regressions

每轮均为：Top1 fixed=1、Top1 regressed=0、first-Gold improved=1、
first-Gold regressed=0、Recall@3 loss=0。
唯一首个Gold排名改善为q033，其余27条unchanged，0 both_failed。
平均收益没有掩盖其他case的排名或Gold覆盖回归。

## K. Unanswerable Behavior

q005：两组各三轮都把退款到账文档排第一，仍不能回答投诉责任/处置。
q034：两组各三轮都把支付失败文档排第一，仍不能回答保本保息承诺。
这两例没有更强的Top1集中现象（原本已三轮一致）。

q036询问股票涨幅，corpus没有所需行情。
V1 Top1两次为 `invoice-issue`、一次为 `payment-coupon`；
V2三次均为 `refund-digital`。
经验Top1一致率从2/3变为1，记录为潜在abstention风险，
不是置信度提高或已测得的错误回答率。无拒答阈值/生成评测。

## L. Stability

| Answerable full-ranking stability | V1 | V2 |
|---|---:|---:|
| identical cases | 27 | 24 |
| changed cases | 1 | 4 |

V1变化为q029（1篇/3篇）；V2变化为q006、q010、q011、q030，
均是非Gold尾部选择/顺序或返回长度变化，Gold始终第一。
V2 q030返回长度在1篇/3篇间变化。
所以完整排序稳定性下降，但正例排名指标和Gold覆盖没有波动。
两组invalid-output、fallback、duplicate removal、dependency-error均为0/108。

## M. Token / Call Cost

| Usage | V1 | V2 |
|---|---:|---:|
| Logical calls | 108 | 108 |
| Input tokens | 27,810 | 40,446 |
| Output tokens | 466 | 458 |
| Total tokens | 28,276 | 40,904 |

V2总token约增加44.7%，输入token约增加45.4%。无usage缺失。
不按未验证的价格计算金额；缓存计费和SDK内部transport retries未独立计量。

## N. Limitations / Tests

小型合成人工审核development set，不是独立held-out业务测试；
prompt设计受到已知失败模式启发，不能据此声明泛化收益。
三轮不足以建立模型确定性、统计显著性或生产稳定性。
完整排序不稳定主要来自不影响Gold的尾部，严格guard可能过于保守；
本轮不事后放宽规则来改变判定。

40项相关工程测试全部通过；Eval Ruff lint和两个新增Python文件formatter check通过。
原始run只读封存，独立重算与实际模型身份补充核验记录在
`eval/runs/reranker-prompt-ab-verification-v1/result.json`。

## O. Decision

**inconclusive**。

总体、hard-negative及q033均改善，零排名/覆盖回归；
但实验前规定“完整排序不稳定case数不能增加”，实际从1增为4，未通过。
因此不能宣布满足全部更优条件。q036近邻集中和token开销也需要保留为风险/成本信息。
这不是 `prompt_v2_worse`：没有观察到正例质量下降。

## P. Production Recommendation

本轮不推广v2到生产，不修改生产prompt。
先在更大的独立hard-negative/multi-fact集合上复核；下一轮提前分别定义
Gold排名稳定性与非Gold尾部稳定性，避免事后选择判据。

## Q. Suggested Next Ablation

暂不增加第三个prompt。先重复验证当前两个冻结版本的稳定性，并补充独立数据。
后续独立消融可比较固定候选和prompt下的abstention gate OFF/ON，
重点用q005/q034/q036及新增unanswerable样本；阈值必须在独立校准集确定。
本轮没有实现、调参或运行该gate。

## R. Suggested Commit Message

```text
feat(eval): add reranker prompt ablation
```
