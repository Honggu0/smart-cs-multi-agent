# Phase 12：逐条人工审核与真实 runtime 门禁

本轮仅修改 eval。没有更改生产链、原始 Gold 或历史冻结文件。

## 当前状态

- `rag-dev-v1`：20 docs / 36 queries，仍为 `synthetic_candidate` / `pending_human_review`。
- 人工工作表：`eval/reviews/rag-dev-v1-review-v1/CHECKLIST.md` 与 `review.json`。36 条均 pending；未发布 reviewed Dataset。
- q005 为人工审核重点：投诉措辞可能超出退款计时文档支持范围。程序不会替人决定相关文档。
- 当前 Python 3.11.4 venv 缺 torch 和 sentence-transformers；已有 BGE cache 没有完整 snapshots/blobs，未配置模型目录。没有安装依赖或下载模型。
- `semantic-runtime-smoke-review-gate-v1`：真实 provider 初始化失败，`runtime_blocked`。维度、向量范数、检索 ID 均 null，未产生语义向量。
- `rag-review-gate-deterministic-v1`：实际 raw retrieval 已保存，`model_quality_metrics=null`。
- `rag-review-gate-comparison-v1`：pending_prerequisites，没有正式 A/B 或质量指标。

## 人工填写和冻结

阅读完整 corpus，人工逐条填写 `review.json`：

1. 确认 query 的 answerability 和 corpus 支持范围；必要时人工编辑 query。
2. 明确 relevant_doc_ids，检查完整性和 hard negatives。answerable=false 时相关 ID 必须为空。
3. 确认 category / difficulty / query_type。
4. 填写 reviewer_note，确认五个 `*_checked` 字段，然后设置 reviewed 或 rejected。
5. 填写非个人信息 pseudonym（例如 reviewer-01）、实际带时区的 ISO review_timestamp，以及 corpus_reviewed=true。

任何 pending/rejected 都禁止最终冻结；rejected 条目需经人工修订后再次审核。不能自动补全 Gold。审核表中的 reviewer_type=human 表示预期审核主体，不表示审核已发生。单元测试的模拟审批只存在于临时目录，不是本 Dataset 的人工审核。

全部完成后执行：

```powershell
.\venv\Scripts\python.exe -B -m eval.retrieval.review --dataset eval/datasets/rag-dev-v1 --finalize eval/reviews/rag-dev-v1-review-v1/review.json --output eval/datasets/rag-dev-v1-reviewed
```

此命令只复制明确的人工决策，生成独立新版本、reviews.json 和 human_review.json。manifest 记录 corpus/query/review SHA256、来源、审核状态、时间和 pseudonym。已有输出目录一律拒绝覆盖。来源依然是 synthetic_reviewed，不能称为生产用户数据。哈希提供完整性与绑定，不提供人的身份认证。

## 严格评分门禁

修复前，一份匹配 SHA 的总括 attestation 可以让仍为 candidate 的 Dataset 进入评分。本轮禁止此路径。

评分必须同时满足：manifest.review_status=fully_reviewed；每条 query.review_status=reviewed；非空 reviewer_note；五项确认；完整且唯一的审核条目；记录与 query 决策一致；review SHA 与 reviewer/time 匹配；summary attestation 绑定同一版本及字节。

评分还必须提供成功的真实 runtime_smoke_v1 证据：同生产 identity、真实 SentenceTransformers、正维度、FAISS 维度一致、有限归一化 document/query norms、正确数量及实际 retrieved IDs。语义 run 的模型及维度必须匹配 smoke。deterministic 的正式评分同样等待真实 runtime，以遵守本次 A/B 前置条件。

失败会抛出异常并阻止计算，不是 warning 后继续。无 `--score` 时允许保存 raw retrieval，但质量指标始终为 null。通用指标数学函数的 unit tests 只验证公式，不产生本 Dataset 的模型质量结论。

## 准备真实环境（本轮未执行安装或下载）

1. 提供已经安装 torch / sentence-transformers / FAISS 的 Python 路径；或在独立环境按现有 `requirements-embedding.txt` 准备依赖。离线安装需要匹配 Python/平台的完整 wheel 包及其依赖。
2. 提供完整本地 SentenceTransformers 模型目录，包含配置、权重、tokenizer 和 modules.json 及所需模块子目录。只有空 cache 目录或模型 ID 不算已准备模型。
3. 本 provider 使用 CPU、local_files_only=True、trust_remote_code=False；eval 额外阻断网络。不要用 deterministic 来替代真实运行。

```powershell
# 替换为真实准备完成的目录；run-id 必须使用新的未存在名称。
.\venv\Scripts\python.exe -B -m eval.retrieval.runtime --run-id semantic-runtime-local-v1 --model D:/models/local-semantic-model
```

成功只证明 docs→真实 embedding→FAISS→query embedding→search 可运行。记录 provider/model/device/dimension、doc/query norms、index dimension 和检索 ID，不计算质量指标。

## 两个前置条件完成后的正式 A/B

使用同一个 reviewed Dataset 和同一个成功 smoke 证据，各自运行一次：

```powershell
.\venv\Scripts\python.exe -B -m eval.retrieval.run --run-id rag-reviewed-deterministic-v1 --dataset eval/datasets/rag-dev-v1-reviewed --provider deterministic_test --score --human-review eval/datasets/rag-dev-v1-reviewed/human_review.json --runtime-evidence eval/runs/semantic-runtime-local-v1
.\venv\Scripts\python.exe -B -m eval.retrieval.run --run-id rag-reviewed-semantic-v1 --dataset eval/datasets/rag-dev-v1-reviewed --provider sentence_transformers --model D:/models/local-semantic-model --score --human-review eval/datasets/rag-dev-v1-reviewed/human_review.json --runtime-evidence eval/runs/semantic-runtime-local-v1
.\venv\Scripts\python.exe -B -m eval.retrieval.run --run-id rag-reviewed-comparison-v1 --compare eval/runs/rag-reviewed-deterministic-v1 eval/runs/rag-reviewed-semantic-v1
```

比较检查相同 corpus/query 字节、审核、生产 identity、runtime 证据和实验参数。chunk=512/overlap=128，TopK=5，no rewrite/reranker/generation；输出 Recall@1/3/5、HitRate@1/3/5、MRR@5 和 category/difficulty/query_type 分组。当前这些指标全部尚未评测。

残余限制：development synthetic corpus、小样本、人工审核尚缺、SDK/模型尚缺；chunk top5 后 doc 去重不补齐，unanswerable 不纳入 answerable retrieval 指标；没有 groundedness、answer accuracy 或生产效果结论。

## 本轮工程验证

269 条 unittest：268 passed / 1 skipped / 0 failures / 0 errors。Ruff check 覆盖 eval；format check 覆盖 eval 共 57 个 Python 文件。新增 8 个审核门禁测试包含模拟临时审批、拒绝 pending/rejected、哈希绑定、不可覆盖和 runtime prerequisite；这些不是人工审核或真实模型质量测试。

`eval/runs/reviewed-gold-gate-validation-v1.json` 记录 43 个历史工程 run、8 个 retrieval artifact 校验通过，539 个既有文件未改变。生产 SHA256 仍为 `22b738e0dee96a489cd170b60cd76ffc678385cc1cafe45d2cc30188e5bf268a`。本轮之前的文件哈希快照另存为 `reviewed-gold-gate-before-v1.json`；可重跑验证，但输出必须使用未存在的新文件名：

```powershell
.\venv\Scripts\python.exe -B -m eval.retrieval.verify_review_gate --before eval/runs/reviewed-gold-gate-before-v1.json --output eval/runs/reviewed-gold-gate-reverify-v1.json
```
