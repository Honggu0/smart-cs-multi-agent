# 智能客服多 Agent 系统（Smart CS Multi-Agent）

**简体中文** | [English](./README.md)

基于 **LangGraph Supervisor 编排**、**FAISS 语义 RAG 与有界重排**、**规则 + 模型双层合规审查** 以及 **MCP 工具持久化** 构建的企业级智能客服工作台。支持意图门控路由、知识库溯源问答、SQLite 工单闭环、三层会话记忆与 SSE 实时执行轨迹追踪。

---

## 核心工程亮点

### 1. 确定性 Supervisor 编排与严格意图门控
- **显式有向图编排（`agent-service/agents/supervisor.py`）**：
  - 主链路：`hydrate_context -> intent_router -> intent_gate -> (clarification | supervisor_route) -> (knowledge_rag | ticket_handler | compliance_check) -> compliance_check -> synthesize -> END`。
  - `intent_router` 强制执行 Pydantic v2 严格校验（`ConfigDict(strict=True, extra="forbid", frozen=True)`）与重复 JSON 键拒绝（`validate_intent_decision`）；非预期或低质量输出直接 fail-closed 进入 `clarification` 澄清分支，绝不误入业务路由。
  - `SupervisorNode.route_decision` 基于已通过校验的 `IntentResult` 执行确定性路由（`uses_llm_for_routing = False`、`RouteDecision`），消除冗余大模型路由调用。
- **有界上下文注入与断点续接**：
  - `hydrate_context_node` 通过 `bound_history`（`max_tokens=4000`）裁剪多轮历史并注入会话实体 `session_entities`，结合 LangGraph `MemorySaver` 实现跨轮状态持久化。

### 2. 语义 RAG 与有界重排管线
- **四阶段检索链路（`agent-service/agents/knowledge_rag.py`、`memory/long_term.py`）**：
  - **Query 改写（`rewrite_query`）**：结合有界近期对话与会话实体上下文，将口语化提问改写为检索友好查询。
  - **语义向量召回**：基于本地 `SentenceTransformer`（如 `BAAI/bge-large-zh-v1.5`，L2 归一化）与持久化 FAISS 索引检索，内置 `IndexCompatibilityError` 向量空间元数据一致性校验。
  - **有界重排校验（`validate_reranker_selection`）**：独立解析并校验重排模型返回的索引序列，自动去重并限定 Top-N 边界，再注入上下文生成带引用来源的回答。
- **检索重排消融评测表现**（`agent-service/eval/runs/reranker-ab-v2/report.md`，28 条可回答测试题，3 次运行均值，0 无效输出 / 0 兜底）：

| 检索方案 | Recall@1 | Hit@1 | Hit@3 | MRR@3 | 说明 |
| --- | :---: | :---: | :---: | :---: | --- |
| 向量基线（仅本地 BGE） | 91.1% | 92.9% | 100.0% | 0.964 | FAISS 语义 Top-5 召回 |
| **终版方案（BGE + 有界重排 Top-3）** | **94.6%** | **96.4%** | **100.0%** | **0.982** | `Recall@1` 与 `Hit@1` 均提升 `+3.6%`，`MRR@3` 提升 `+0.018` |

### 3. 双层合规审查与 MCP 工单持久化
- **规则引擎 + 结构化大模型双层审查（`agent-service/agents/compliance_checker.py`）**：
  - 结合正则 PII 脱敏检测（`SENSITIVE_PATTERNS`：手机号、身份证号、银行卡号、邮箱）与违规词汇规则库（`FORBIDDEN_TERMS`，`< 2ms`）及严格 `ComplianceDecision` / `ComplianceResult` 结构化复核。
  - 所有 `knowledge_rag` 与 `ticket_handler` 回复均强制经过 `compliance_check` 后方可进入 `synthesize`，未通过合规校验时自动切换为人工转接兜底话术。
- **MCP 工具服务与工单持久化（`agent-service/mcp/`）**：
  - 基于 JSON-RPC 2.0 规范实现 `MCPToolServer` 工具注册、发现与调用，工具执行上下文 `ToolContext(user_id)` 由服务端鉴权派生，禁止客户端伪造。
  - 工单写入与属主隔离查询持久化至 SQLite（`SQLiteTicketStore`，默认 `.local/tickets.sqlite3` 或通过 `TICKET_DB_PATH` 指定）。

### 4. 三层记忆、Bearer 鉴权与 SSE 全链路观测
- **三层记忆系统**：
  - **工作记忆（`WorkingMemory`）**：进程内单次请求与会话实体上下文；
  - **短期记忆（`ShortTermMemory`）**：Redis 滑动窗口（保留最近 `20` 轮、`30` 分钟 TTL），Redis 不可用时自动降级进程内存；
  - **长期记忆（`LongTermMemory`）**：磁盘持久化 FAISS 向量索引。
- **身份认证与流式可观测性（`agent-service/api/auth.py`、`api/main.py`）**：
  - 基于 SHA-256 Bearer Token 鉴权（`SMARTCS_AUTH_FILE`）与 HMAC-SHA256 签名绑定属主的 `session_id`（`<nonce>.<hmac>`）。
  - `POST /api/chat/stream` 实时推送 `session`、`trace`、`state`、`result`、`done` 与 `error` SSE 事件，并集成 OpenTelemetry / Jaeger 全链路 Span 追踪（`trace_agent_call`）。

---

## 系统架构

```mermaid
flowchart LR
    User([用户请求]) --> Auth[FastAPI 鉴权与会话<br/>Bearer SHA-256 + HMAC 会话]
    Auth --> Hydrate[hydrate_context<br/>Redis 有界历史 + 会话实体]
    Hydrate --> Router[intent_router<br/>意图识别与实体抽取]
    Router --> Gate{intent_gate<br/>严格 Pydantic 校验}

    Gate -- 校验失败 / 意图不明 --> Clarify[clarification<br/>澄清引导] --> EndClarify([END])
    Gate -- 校验通过 --> SupRoute[supervisor_route<br/>确定性 RouteDecision]

    SupRoute -- knowledge_rag --> RAG[knowledge_rag<br/>Query改写 + FAISS + 有界重排]
    SupRoute -- ticket_handler --> Ticket[ticket_handler<br/>MCP 工具 + SQLite 持久化]
    SupRoute -- compliance_checker --> Comp[compliance_check<br/>PII/敏感词规则 + 模型复核]

    RAG --> Comp
    Ticket --> Comp
    Comp --> Synth[synthesize<br/>汇总生成最终回复]
    Synth --> SSE([SSE 流式输出: trace / state / result / done])
```

---

## 技术栈

| 层级 | 核心技术 |
| --- | --- |
| **后端与接口** | Python 3.11+、FastAPI、Uvicorn、Pydantic v2（`strict=True`）、HTTPBearer + HMAC-SHA256 |
| **Agent 编排** | LangChain、LangGraph（`StateGraph`、`MemorySaver`、`stream_mode="updates"`） |
| **RAG 与记忆** | FAISS（`faiss-cpu`）、SentenceTransformers（`BAAI/bge-large-zh-v1.5`）、Redis 7 |
| **工具与存储** | Model Context Protocol（`mcp`）、SQLite（`SQLiteTicketStore`） |
| **可观测性** | OpenTelemetry（`opentelemetry-api/sdk`）、OTLP Exporter、Jaeger |
| **前端与基础设施** | 内置静态 Web 工作台（`/` 挂载）、Docker & Docker Compose |

---

## 目录结构

```text
smart-cs-multi-agent/
├── agent-service/                  # Python LangGraph + FastAPI 核心服务
│   ├── agents/                     # supervisor、intent_router、knowledge_rag、ticket_handler、compliance_checker
│   ├── api/                        # FastAPI 入口、REST/SSE 接口与 Bearer/HMAC 认证
│   ├── eval/                       # 工程单测套件、检索消融实验记录与行为契约
│   ├── frontend/                   # 内置 Web 交互界面（index.html、app.js、styles.css）
│   ├── mcp/                        # MCP JSON-RPC 工具服务端与 SQLiteTicketStore
│   ├── memory/                     # WorkingMemory、Redis ShortTermMemory、FAISS LongTermMemory 与向量化
│   ├── scripts/                    # setup_local_auth.py 等本地初始化脚本
│   ├── tracing/                    # OpenTelemetry 链路埋点与 AgentMetrics
│   ├── .env.example                # 后端环境变量模板
│   ├── Dockerfile                  # agent-service 容器构建文件
│   ├── requirements.txt            # 核心 Python 依赖
│   ├── requirements-embedding.txt  # 可选本地 SentenceTransformers 推理依赖
│   └── requirements-eval.txt       # 评测代码检查工具（ruff）
├── docs/                           # 架构设计、代码解析与部署文档
├── docker-compose.yml              # Redis、agent-service 与 Jaeger 编排配置
├── README.md                       # 英文文档
├── README_ZH.md                    # 中文文档
├── LICENSE                         # MIT 开源协议
└── .gitignore
```

---

## 本地启动指南

### 前置依赖
- **Python 3.11+**
- **Docker** & **Docker Compose**（用于启动 Redis、Jaeger 或容器化运行）

### 1. 启动基础依赖（Redis & Jaeger）

在项目根目录启动 Redis（短期记忆）与 Jaeger（可选全链路追踪界面）：

```bash
docker compose up -d redis jaeger
```

- **Redis**：`localhost:6379`
- **Jaeger UI**：<http://localhost:16686>

### 2. 配置后端环境变量

后端从 `agent-service/.env` 读取配置。请复制 `agent-service/.env.example` 为 `agent-service/.env` 并填入你的凭据（切勿将含真实密钥的 `.env` 提交到公开仓库）：

```bash
cd agent-service
cp .env.example .env
```

`agent-service/.env` 配置示例：

```dotenv
# 大模型配置
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4o

# Redis（短期记忆）
REDIS_URL=redis://localhost:6379/0

# 向量存储（长期记忆）
VECTOR_STORE_TYPE=faiss
FAISS_INDEX_PATH=./vector_store/faiss_index
EMBEDDING_PROVIDER=sentence_transformers
# 本地模型目录或已缓存的 HuggingFace 模型 ID（如 D:/models/bge-large-zh-v1.5）
EMBEDDING_MODEL=

# OpenTelemetry（本地未启动 Collector 时留空即可）
OTEL_SERVICE_NAME=smart-cs-multi-agent
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
OTEL_TRACES_SAMPLER=always_on

# 服务与本地认证 / 工单存储
HOST=127.0.0.1
PORT=8000
SMARTCS_AUTH_FILE=.local/auth.json
# TICKET_DB_PATH=.local/tickets.sqlite3
```

> **必填说明**：`OPENAI_API_KEY`、`OPENAI_BASE_URL`、`MODEL_NAME` 与 `EMBEDDING_MODEL`（使用 `sentence_transformers` 语义检索时）需在启动前配置完成；若本地未运行 OTLP Collector，可将 `OTEL_EXPORTER_OTLP_ENDPOINT=` 置空以避免连接报错。

### 3. 安装依赖并初始化本地认证凭据

```bash
cd agent-service
python -m venv venv
# Windows: venv\Scripts\activate | Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-embedding.txt

# 生成本地演示 Bearer 凭据（.local/auth.json 与 .local/demo-credentials.json）
python scripts/setup_local_auth.py
```

### 4. 启动 `agent-service` 与运行测试

启动 FastAPI 服务（默认监听 `http://127.0.0.1:8000`）：

```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

- Web 交互页：<http://127.0.0.1:8000/>（从 `agent-service/.local/demo-credentials.json` 复制演示 Token 填入页面即可体验）
- Swagger 接口文档：<http://127.0.0.1:8000/docs>
- 健康检查接口：<http://127.0.0.1:8000/health>

运行工程单元测试套件：

```bash
python -B -m unittest discover -s eval/tests -q
```

---

## 核心 API 概览

受保护接口均需携带 `Authorization: Bearer <token>` 请求头，完整请求与响应 Schema 请参考 `/docs`。

| 接口 | 说明 |
| --- | --- |
| `GET /health` | 服务健康探针（公开） |
| `GET /api/me` | 获取当前认证用户的 `user_id` |
| `POST /api/chat` | 同步对话接口，一次性返回最终回复、`intent`、`compliance_passed` 与 `trace_steps` |
| `POST /api/chat/stream` | SSE 流式对话接口，实时推送 `session`、`trace`、`state`、`result`、`done` 与 `error` 事件 |
| `GET /api/history/{session_id}` | 查询当前属主用户的指定会话历史 |
| `GET /api/tools`, `POST /api/tools/call` | MCP 工具发现与调用接口 |
| `GET /api/metrics` | 获取 Agent 执行指标与近期 MCP 工具调用记录 |

---

## 常见问题

- **启动报错 `503 本地认证尚未正确配置`**：在 `agent-service/` 目录下执行 `python scripts/setup_local_auth.py` 生成 `.local/auth.json`，或检查 `SMARTCS_AUTH_FILE` 路径。
- **Embedding 初始化失败**：确认已安装 `requirements-embedding.txt` 中的 `sentence-transformers`，并将 `EMBEDDING_MODEL` 指向有效的本地模型目录（如 `BAAI/bge-large-zh-v1.5`）。
- **Redis 连接不可用**：通过 `docker compose up -d redis` 启动 Redis；若未启动 Redis，`ShortTermMemory` 会自动降级为进程内存储。
- **FAISS 索引维度冲突（`IndexCompatibilityError`）**：切换 `EMBEDDING_MODEL` 后需清理 `FAISS_INDEX_PATH` 下的旧索引文件再重启服务。

---

## 许可证

本项目采用 [MIT License](./LICENSE) 开源协议。
