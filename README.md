# Smart Customer Service Multi-Agent System (智能客服多 Agent 系统)

[简体中文](./README_ZH.md) | **English**

An enterprise multi-agent customer service workbench built on **LangGraph Supervisor orchestration**, **semantic FAISS RAG with bounded reranking**, **dual-layer compliance guardrails**, and **MCP tool persistence**. It supports intent classification, policy Q&A, SQLite-backed ticket workflows, three-tier conversational memory, and real-time SSE execution tracing.

---

## Core Engineering Highlights

### 1. Deterministic Supervisor & Strict Intent Gate Orchestration
- **Explicit Graph Topology (`agent-service/agents/supervisor.py`)**:
  - Execution follows `hydrate_context -> intent_router -> intent_gate -> (clarification | supervisor_route) -> (knowledge_rag | ticket_handler | compliance_check) -> compliance_check -> synthesize -> END`.
  - `intent_router` enforces strict Pydantic v2 validation (`ConfigDict(strict=True, extra="forbid", frozen=True)`) and duplicate-JSON-key rejection (`validate_intent_decision`). Invalid or ambiguous outputs fail closed into `clarification` rather than entering business routes.
  - `SupervisorNode.route_decision` enforces deterministic routing (`uses_llm_for_routing = False`, `RouteDecision`) over the validated `IntentResult` without redundant LLM classification.
- **Bounded Context & Checkpointing**:
  - `hydrate_context_node` trims multi-turn history via `bound_history` (`max_tokens=4000`), injects active `session_entities`, and preserves state across turns with LangGraph `MemorySaver`.

### 2. Semantic RAG & Bounded Reranker Pipeline
- **Four-Stage Retrieval Pipeline (`agent-service/agents/knowledge_rag.py`, `memory/long_term.py`)**:
  - **Query Rewrite (`rewrite_query`)**: Rewrites colloquial queries into domain-specific retrieval queries using bounded recent conversation and entity context.
  - **Semantic Vector Search**: Encodes documents and queries using local `SentenceTransformer` embeddings (e.g., `BAAI/bge-large-zh-v1.5`, L2-normalized) over a persisted FAISS index guarded by `IndexCompatibilityError` embedding-space metadata verification.
  - **Bounded Reranking (`validate_reranker_selection`)**: Independently validates reranker token outputs, deduplicates candidate indices, and bounds Top-N selection before injecting context into answer generation.
- **Retrieval Ablation Benchmark** (`agent-service/eval/runs/reranker-ab-v2/report.md`, 28 answerable queries, 3-run mean, 0 invalid outputs / 0 fallbacks):

| Retrieval Strategy | Recall@1 | Hit@1 | Hit@3 | MRR@3 | Notes |
| --- | :---: | :---: | :---: | :---: | --- |
| Dense Baseline (Local BGE only) | 91.1% | 92.9% | 100.0% | 0.964 | Semantic FAISS Top-5 retrieval |
| **Final (`BGE + Bounded Reranker Top-3`)** | **94.6%** | **96.4%** | **100.0%** | **0.982** | `+3.6%` Recall@1 & Hit@1, `+0.018` MRR@3 |

### 3. Dual-Layer Compliance Guardrail & MCP Tooling
- **Rule + Typed LLM Compliance (`agent-service/agents/compliance_checker.py`)**:
  - Combines regex PII detection (`SENSITIVE_PATTERNS`: phone, ID card, bank card, email) and `FORBIDDEN_TERMS` rules (`< 2ms`) with strict `ComplianceDecision` / `ComplianceResult` schema validation.
  - Every `knowledge_rag` and `ticket_handler` reply is routed through `compliance_check` before `synthesize`; blocked responses trigger a safe human-handoff message.
- **MCP Tool Server & Durable Ticket Store (`agent-service/mcp/`)**:
  - Implements JSON-RPC 2.0 tool registration, discovery, and invocation (`MCPToolServer`) with server-derived `ToolContext(user_id)`.
  - Ticket creation and owner-scoped queries are persisted in SQLite (`SQLiteTicketStore`, default `.local/tickets.sqlite3` or `TICKET_DB_PATH`).

### 4. Three-Tier Memory, Bearer Auth & SSE Observability
- **Three-Tier Memory Architecture**:
  - **Working Memory**: In-process request/entity context (`WorkingMemory`).
  - **Short-Term Memory**: Redis sliding window (`20` turns, `30m` TTL) with automatic in-memory fallback (`ShortTermMemory`).
  - **Long-Term Memory**: Persisted FAISS vector index (`LongTermMemory`).
- **Owner-Bound Auth & Streaming (`agent-service/api/auth.py`, `api/main.py`)**:
  - SHA-256 Bearer token verification (`SMARTCS_AUTH_FILE`) and HMAC-signed opaque `session_id` (`<nonce>.<hmac>`).
  - `POST /api/chat/stream` emits real-time SSE events (`session`, `trace`, `state`, `result`, `done`, `error`), paired with OpenTelemetry / Jaeger span tracing (`trace_agent_call`).

---

## System Architecture

```mermaid
flowchart LR
    User([User Request]) --> Auth[FastAPI Auth & Session<br/>Bearer SHA-256 + HMAC Session]
    Auth --> Hydrate[hydrate_context<br/>Redis Bounded History + Entities]
    Hydrate --> Router[intent_router<br/>Intent & Entity Extraction]
    Router --> Gate{intent_gate<br/>Strict Pydantic Validation}

    Gate -- Invalid / Ambiguous --> Clarify[clarification<br/>Clarify Request] --> EndClarify([END])
    Gate -- Valid --> SupRoute[supervisor_route<br/>Deterministic RouteDecision]

    SupRoute -- knowledge_rag --> RAG[knowledge_rag<br/>Rewrite + FAISS + Reranker]
    SupRoute -- ticket_handler --> Ticket[ticket_handler<br/>MCP Tool + SQLite]
    SupRoute -- compliance_checker --> Comp[compliance_check<br/>PII / Forbidden Terms + LLM]

    RAG --> Comp
    Ticket --> Comp
    Comp --> Synth[synthesize<br/>Assemble Final Response]
    Synth --> SSE([SSE Stream: trace / state / result / done])
```

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Backend & API** | Python 3.11+, FastAPI, Uvicorn, Pydantic v2 (`strict=True`), HTTPBearer + HMAC-SHA256 |
| **Agent Orchestration** | LangChain, LangGraph (`StateGraph`, `MemorySaver`, `stream_mode="updates"`) |
| **RAG & Memory** | FAISS (`faiss-cpu`), SentenceTransformers (`BAAI/bge-large-zh-v1.5`), Redis 7 |
| **Tools & Persistence** | Model Context Protocol (`mcp`), SQLite (`SQLiteTicketStore`) |
| **Observability** | OpenTelemetry (`opentelemetry-api/sdk`), OTLP Exporter, Jaeger |
| **Frontend & Infra** | Static HTML/CSS/JS Workbench (served at `/`), Docker & Docker Compose |

---

## Project Structure

```text
smart-cs-multi-agent/
├── agent-service/                  # Python LangGraph + FastAPI core service
│   ├── agents/                     # supervisor, intent_router, knowledge_rag, ticket_handler, compliance_checker
│   ├── api/                        # FastAPI app, REST/SSE endpoints & Bearer/HMAC auth
│   ├── eval/                       # Engineering test suite, retrieval AB runs & contracts
│   ├── frontend/                   # Built-in web UI (index.html, app.js, styles.css)
│   ├── mcp/                        # MCP JSON-RPC tool server & SQLiteTicketStore
│   ├── memory/                     # WorkingMemory, Redis ShortTermMemory, FAISS LongTermMemory & embeddings
│   ├── scripts/                    # setup_local_auth.py & local utilities
│   ├── tracing/                    # OpenTelemetry instrumentation & AgentMetrics
│   ├── .env.example                # Backend environment variable template
│   ├── Dockerfile                  # Container image for agent-service
│   ├── requirements.txt            # Core Python dependencies
│   ├── requirements-embedding.txt  # Optional SentenceTransformers runtime
│   └── requirements-eval.txt       # Evaluation lint tooling (ruff)
├── docs/                           # Architecture, walkthrough & deployment guides
├── docker-compose.yml              # Redis, agent-service & Jaeger stack
├── README.md                       # English README
├── README_ZH.md                    # Chinese README
├── LICENSE                         # MIT License
└── .gitignore
```

---

## Local Quick Start

### Prerequisites
- **Python 3.11+**
- **Docker** & **Docker Compose** (for Redis / Jaeger or containerized startup)

### 1. Start Infrastructure Services (Redis & Jaeger)

Run from the repository root to start Redis (short-term memory) and Jaeger (optional tracing UI):

```bash
docker compose up -d redis jaeger
```

- **Redis**: `localhost:6379`
- **Jaeger UI**: <http://localhost:16686>

### 2. Configure Backend Environment

The backend loads configuration from `agent-service/.env`. Copy `agent-service/.env.example` to `agent-service/.env` and fill in your credentials (never commit `.env` with real secrets):

```bash
cd agent-service
cp .env.example .env
```

Reference `agent-service/.env` template:

```dotenv
# LLM Provider
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
MODEL_NAME=gpt-4o

# Redis (Short-Term Memory)
REDIS_URL=redis://localhost:6379/0

# Vector Store (Long-Term Memory)
VECTOR_STORE_TYPE=faiss
FAISS_INDEX_PATH=./vector_store/faiss_index
EMBEDDING_PROVIDER=sentence_transformers
# Local model directory or cached HuggingFace model ID (e.g. D:/models/bge-large-zh-v1.5)
EMBEDDING_MODEL=

# OpenTelemetry (Leave empty to disable OTLP export locally)
OTEL_SERVICE_NAME=smart-cs-multi-agent
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317
OTEL_TRACES_SAMPLER=always_on

# Server & Local Auth / Ticket Storage
HOST=127.0.0.1
PORT=8000
SMARTCS_AUTH_FILE=.local/auth.json
# TICKET_DB_PATH=.local/tickets.sqlite3
```

> **Required keys**: `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `MODEL_NAME`, and `EMBEDDING_MODEL` (for `sentence_transformers` semantic retrieval) should be configured before startup. If no local OTLP collector is running, set `OTEL_EXPORTER_OTLP_ENDPOINT=` (empty) to avoid export connection errors.

### 3. Install Dependencies & Provision Local Auth

```bash
cd agent-service
python -m venv venv
# Windows: venv\Scripts\activate | Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-embedding.txt

# Generate local demo Bearer tokens (.local/auth.json & .local/demo-credentials.json)
python scripts/setup_local_auth.py
```

### 4. Start `agent-service` & Run Tests

Launch the FastAPI server (default `http://127.0.0.1:8000`):

```bash
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000
```

- Web UI: <http://127.0.0.1:8000/> (copy a demo token from `agent-service/.local/demo-credentials.json` to sign in)
- Swagger API Docs: <http://127.0.0.1:8000/docs>
- Health Check: <http://127.0.0.1:8000/health>

Run the engineering unit test suite:

```bash
python -B -m unittest discover -s eval/tests -q
```

---

## Core API Overview

Protected endpoints require the `Authorization: Bearer <token>` header; see `/docs` for full schemas.

| Method & Path | Description |
| --- | --- |
| `GET /health` | Service health probe (public) |
| `GET /api/me` | Return authenticated `user_id` |
| `POST /api/chat` | Synchronous chat endpoint returning final reply, `intent`, `compliance_passed`, and `trace_steps` |
| `POST /api/chat/stream` | SSE streaming endpoint emitting `session`, `trace`, `state`, `result`, `done`, and `error` events |
| `GET /api/history/{session_id}` | Retrieve owner-scoped conversation history |
| `GET /api/tools`, `POST /api/tools/call` | MCP tool discovery and JSON-RPC style tool invocation |
| `GET /api/metrics` | System agent metrics and recent MCP tool call logs |

---

## Troubleshooting

- **Startup fails with `503 本地认证尚未正确配置`**: Run `python scripts/setup_local_auth.py` inside `agent-service/` to provision `.local/auth.json`, or check `SMARTCS_AUTH_FILE`.
- **Embedding initialization fails**: Ensure `requirements-embedding.txt` (`sentence-transformers`) is installed and `EMBEDDING_MODEL` points to a valid local model directory (e.g. `BAAI/bge-large-zh-v1.5`).
- **Redis connection unavailable**: Start Redis via `docker compose up -d redis`; if Redis is stopped, `ShortTermMemory` falls back to in-process memory automatically.
- **FAISS index dimension mismatch (`IndexCompatibilityError`)**: Delete the old index under `FAISS_INDEX_PATH` and restart the service whenever switching `EMBEDDING_MODEL`.

---

## License

This project is licensed under the [MIT License](./LICENSE).
