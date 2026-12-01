# Phase 12：本地 BGE runtime 验证

本次验证已完成，`runtime_status=operational`。这是实际离线 semantic runtime 证据，不是 RAG 质量评测。

## 同一 Eval 环境

- executable：`D:/develop/agent/smart-cs-multi-agent/python-impl/.venv-rag-runtime/Scripts/python.exe`
- pip：同一 venv 的 `Scripts/pip.exe`，pip 23.1.2。
- Python 3.11.4；torch 2.14.1+cpu；sentence-transformers 3.4.1；transformers 4.57.6；FAISS 1.15.0。
- 独立 runtime venv 继承基础 Python，并只读使用生产 venv 的部分依赖。原生产 venv 的 embedding 依赖仍未安装；本次没有安装或升级依赖。
- `requirements-embedding.txt` 仍是原有的 `sentence-transformers==3.4.1`。

## 离线与模型兼容性

模型目录：`D:/develop/model/bge-large-zh-v1.5`，模型标识 BAAI/bge-large-zh-v1.5。
实际配置记载导出版本 SentenceTransformers 2.2.2 / Transformers 4.28.1。未修改任何模型文件；文件 SHA256 前后相同。

新的 `eval/retrieval/local_runtime.py` 按顺序运行：

1. 最小 SentenceTransformer 加载与一条文本 encode，尚未实例化 LongTermMemory。
2. 项目真实 `SentenceTransformersEmbeddingProvider` 的 document batch 与 query encode。
3. 三条独立 smoke 文档，真实向量送入 `FAISS IndexFlatIP(1024)`。
4. 原有 `real_runtime_smoke`，使用临时 LongTermMemory/FAISS index。

各阶段使用同一 Python，并设置 HF_HUB_OFFLINE=1、TRANSFORMERS_OFFLINE=1、EMBEDDING_PROVIDER=sentence_transformers、EMBEDDING_MODEL=上述绝对路径。SDK 加载使用 local_files_only=True、device=cpu、trust_remote_code=False；各模型阶段额外阻断网络 socket 连接。

Deterministic provider 的构造及 embedding 方法设为计数后立即失败的 guard；本次调用数为 0。guard 仅防止替身进入执行，不替换真实语义模型。原 smoke runner 返回值另通过已有 real runtime gate 验证。

重跑时使用两个未存在的新 run-id，旧目录不可覆盖：

```powershell
.\.venv-rag-runtime\Scripts\python.exe -B -m eval.retrieval.local_runtime --model D:\develop\model\bge-large-zh-v1.5 --run-id local-bge-semantic-validation-v2 --project-smoke-id semantic-runtime-local-bge-v2
```

## 实测结果

最小 encode shape=(1,1024)，维度1024，L2 norm=1.0000001192。
项目 Provider：3 条文档批量输入 shape=(3,1024)，1 条 query shape=(1024,)；显式 document batch 调用1次，query调用1次（query内部仍通过真实 document encoder，因此共两批encode）。document norms=[0.9999999404,1.0,1.0]，query norm=1.0。所有保存向量都有限、非零、归一化。

独立 corpus：退款到账时间 / 修改登录密码 / 信用卡账单日。Query：退款的钱什么时候能回来？

| Rank | Doc ID | Inner-product similarity |
|---|---|---:|
| 1 | doc-a | 0.6667929888 |
| 2 | doc-c | 0.3655991554 |
| 3 | doc-b | 0.3445828557 |

模型维度、Provider维度、FAISS维度均1024。这个功能性 smoke 的排名不能证明 Recall/MRR 改善。

现有项目 smoke `semantic-runtime-local-bge-v1` 同样 completed：3 docs / 1 document batch / 3 query embeddings，doc/query norms均接近1，index_dimension=1024。该 runner 的 completed 原状态不改；本次总验证 artifact 明确记录 runtime_status=operational。

## Artifacts 与验证

- `eval/runs/local-bge-semantic-validation-v1/`：模型/生产/历史文件 SHA256 快照、环境、minimal_load、provider、independent_smoke、原始 .npy 向量、总结果和错误文件（本次为空）。
- `eval/runs/semantic-runtime-local-bge-v1/`：原有项目 smoke 的真实预测、范数、检索结果及环境。
- `eval/runs/local-bge-semantic-validation-checks-v1.json`：后续完整性、向量、测试与 gate 验证。

22 条专项测试通过；Ruff check 与58个Python文件的format check通过；runtime pip check通过。567个历史 Dataset/review/run 文件未变，生产源码 identity 未变。

36条Gold仍为pending。quality_status=pending_gold_review，所有Recall/HitRate/MRR指标仍为null；未执行正式A/B。剩余前置阻塞是人工Gold审核，本轮不处理。
