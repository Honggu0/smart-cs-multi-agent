# Development status

The project has a tested customer-service prototype and a frozen development evaluation history. It is not yet ready for an untrusted public deployment.

## Completed foundations

- Strict Ticket proposals and fail-closed execution; owner-scoped Ticket queries.
- Strict Compliance decisions and deterministic rule precedence.
- Validated bounded reranker output.
- Strict IntentRouter integrated into LangGraph; deterministic Supervisor execution policy.
- Bounded Redis conversational hydration and structured session entity context.
- Pluggable semantic embeddings; offline BGE runtime and reviewed retrieval benchmark.
- Embedding, reranker, prompt, and abstention development evaluations. Simple similarity abstention was insufficient; no production threshold was added.
- Phase 16: real Ticket create/query through the local tool dispatcher, server-side validation, protected tool context, no automatic retry of uncertain writes.
- Phase 17: local Bearer authentication, server-derived Graph identity, owner-bound signed sessions, authenticated REST/SSE/history, and local credential provisioning.
- Phase 18: SQLite-backed API Ticket tools, transactional inserts, restart recovery and ownership-preserving queries; database setup failures abort startup.

Phase 16 evidence and scope: [eval/PHASE16_TICKET_TOOL_INTEGRATION.md](eval/PHASE16_TICKET_TOOL_INTEGRATION.md).
Phase 17 evidence and scope: [eval/PHASE17_API_AUTH.md](eval/PHASE17_API_AUTH.md). Current startup steps: [LOCAL_DEMO.md](LOCAL_DEMO.md).
Phase 18 evidence and scope: [eval/PHASE18_TICKET_PERSISTENCE.md](eval/PHASE18_TICKET_PERSISTENCE.md).

## Ordered remaining work

| Stage | Concrete acceptance criteria |
|---|---|
| Local authentication completed | Phase 17 covers provisioned Bearer credentials and signed owner-bound sessions; expiry, online revocation and enterprise account management remain outside this local-demo contract |
| Durable Ticket repository completed | Phase 18 covers local SQLite recovery and transaction/ownership tests; backup automation, multi-worker load and schema migrations remain outside this contract |
| Idempotent writes | Same authorized request key creates at most one record; conflicting key reuse rejected; unknown outcomes recoverable |
| Action policy | Explicit permissions/eligibility/risk/approval requirements; deterministic enforcement before writes; unavailable policy checks fail closed |
| MCP transport | If remote interoperability is required, real standard transport and lifecycle tests; current local dispatcher is not sufficient evidence |
| Runtime reliability | Redis/fallback TTL behavior, worker/checkpoint topology, startup/shutdown checks and failure recovery |
| Observability | Request/trace correlation, LLM/tool latency and status, privacy-preserving logs and bounded retention |
| Deployment validation | Reproducible launch, configuration checks, authenticated API/SSE end-to-end tests, deployment documentation |
| Independent evaluation | Larger reviewed business data, evidence sufficiency/live-data slices, failure cases beyond the 36-query development set |
| Optional Planner | Only after the above: bounded DAG validation/execution/re-plan and side-effect guards, if the product needs multi-task planning |

Each stage should keep prior immutable evidence, change one core variable, and state its remaining limits. This checklist is a development plan, not a claim that these controls already exist.
