# Phase 16 — Ticket tool execution boundary

This is a bounded continuation of development, not a declaration that the project is production-ready.

## Findings and scope

Before this change, `TicketHandlerAgent` executed `TicketStore.create/query` directly. The registered MCP `ticket_create` generated a demo response without storing a queryable record. `requires_auth` was metadata without enforcement. The API tool-call endpoint did not supply any caller context.

This phase changes Ticket execution and its necessary Graph/API injection points. Ticket prompts, routing, Compliance, RAG, Memory, embedding, dependency requirements, human Gold, and historical evaluation runs are unchanged.

## Implemented chain

```text
TicketHandler
  -> existing strict TicketAction validation
  -> TicketToolClient
  -> in-process tools/call JSON-RPC dispatcher
  -> protected ticket handler (runtime validation again)
  -> TicketStore
  -> validated tool response
  -> existing business reply / Compliance
```

The FastAPI application passes a client for its existing server into the Graph. Creation and querying share that server's repository. Standalone Agent construction retains repository injection for existing callers/tests, but Agent execution no longer calls repository CRUD methods.

The old contracts and repository were moved to `mcp/ticket_contracts.py` and `mcp/ticket_store.py`, with public compatibility exports from `agents/ticket_handler.py`. Their previous validation, ownership rules, and field behavior remain intact. The added business result status is `tool_error`.

## Execution contract

- `ticket_create` is marked write; `ticket_query` is marked read-only. Both require out-of-band `ToolContext`.
- Model proposals cannot supply `user_id` or `_context`; extra arguments are rejected.
- `create` must be explicit and supply valid summary/details. The handler revalidates even for direct dispatcher calls.
- Query ownership remains enforced at the repository. The client also rejects successful query payloads with a mismatched owner or ticket ID.
- Public `/api/tools/call` and raw JSON-RPC calls lack the internal context and cannot execute Ticket tools. A body field named `context` does not grant authority.
- Missing/blank/non-string/`anonymous` caller identities cannot invoke Ticket tools. Agent responses use `tool_error` for these tool-context failures; this is an intentional tightening of anonymous access.
- Tool exceptions and malformed responses cannot be represented as successful tickets. Protected tool error messages are reduced to exception types; dependency text is not released to the user.
- LLM exceptions still propagate before execution. Tool failures return `tool_error` without retry.
- A write may commit before a response failure. The status therefore means an unknown write outcome, not a guarantee of zero writes for every infrastructure failure. The response warns against automatically submitting again.

## Before / after evidence

| Behavior | Before | After |
|---|---|---|
| Five frozen invalid/unsupported Ticket proposals | 0 writes | 0 writes; no tool dispatch |
| Valid create | 1 stored ticket | 1 stored ticket through tools |
| Same-owner query | success, 0 writes | success, 0 writes through tools |
| Cross-owner query | forbidden, no content | forbidden, no content through tools |
| LLM dependency exception | propagated, 0 writes | propagated, no tool dispatch |
| Public unauthenticated MCP create | demo success | denied, 0 writes |
| Create then query via default registry | demo create, no query tool | actual stored record, protected query |
| Handler fails before commit | previously no Agent tool path | tool_error, 0 writes, 1 attempt |
| Handler fails after commit | previously no Agent tool path | tool_error/unknown outcome, 1 write, no retry |

Frozen evidence:

- `eval/runs/ticket-mcp-before-v1`: pre-change original 23 engineering cases.
- `eval/runs/ticket-mcp-tool-boundary-before-v1`: pre-change unauthenticated demo call and exact source snapshot of the four changed existing modules.
- `eval/runs/ticket-mcp-v1`: same 23 original cases; **23 unchanged, 0 unexpected regressions, 0 harness errors**. Historical mismatches against baseline-v1 remain visible and are not recast as correct designs.
- `eval/runs/ticket-mcp-verification-v1`: actual protected tool calls, synthetic raw results, environment, full unittest log, and historical integrity results. The public-call change is explicitly `intentional_behavior_change`.

Current production SHA256 identity: `acad77abce962e3f135689fca578d0cd77278e3b8dfc322ab4f92e8f802ab6c1`.

## Tests and harness changes

Changed production files (seven):

- `agents/ticket_handler.py`: execution through a client; compatibility exports; tool-error responses.
- `agents/supervisor.py`: optional Ticket client injection only; routing and Graph topology unchanged.
- `api/main.py`: passes the application's shared tool server client into the Graph.
- `mcp/mcp_server.py`: enforces protected caller context, advertises read/write metadata, replaces the Ticket demo registration.
- New `mcp/ticket_contracts.py`: moved strict contracts plus `tool_error`.
- New `mcp/ticket_store.py`: moved existing in-memory repository.
- New `mcp/ticket_tools.py`: real protected create/query handlers and local JSON-RPC client.

Eval/documentation changes:

- New `eval/tests/test_ticket_mcp.py`, `eval/verify_ticket_mcp.py`, this report, and `DEVELOPMENT_STATUS.md`.
- New `eval/contracts/ticket-mcp-regression-v1.json` and six `ticket-mcp-embedding-provider-*.json` component regression contracts.
- Updated test contract references in `test_characterization.py`, `test_behavior_diff.py`, `test_embedding_provider.py`, `test_intent_integration.py`, `test_intent_validation.py`, `test_memory_hydration.py`, `test_session_entities.py`, and `test_supervisor_policy.py`.
- Updated historical-source fixtures in `test_reranker_ab.py` and historical pending-review fixture selection in `test_retrieval_ab_infrastructure.py`.
- New immutable runs listed above. No dependency files were changed.

- Before development: 307 tests ran, with 1 existing review-consistency error and 1 opt-in local semantic smoke skip.
- After development: **320 tests ran; 319 passed, 1 skipped**. Thirteen new Ticket MCP tests include invalid proposals, real dispatcher calls, owner isolation, spoofed context, tool/dependency failures, unknown write outcomes, result validation, Graph injection, and default registry behavior.
- Ruff lint passes for Eval, MCP, and the changed Agent/Graph/API modules. Formatter checks pass for changed Python files.
- Integrity verification passed for **45 engineering runs and 29 sealed artifacts**, plus the new verification run itself. No frozen run was overwritten.

New regression contracts preserve previous expectations and add only the seven explicitly changed production paths to the allowed scope. Tests now reference these new contracts; old contracts remain unchanged.

The previously failing review test audits the pending review saved in `HUMAN_ACCEPTANCE.json`, rather than expecting the now-finalized live review to still be pending. Gold judgments and reviewed datasets were not edited.

Two reranker infrastructure tests explicitly bind to the archived source identity when testing that archived loader / synthetic dependency failure. A separate assertion proves the live whole-project identity gate still rejects old baseline inputs under changed production code. Real evaluation gates were not weakened, and no quality experiment was rerun.

Reproduce:

```powershell
.\venv\Scripts\python.exe -B -m unittest discover -s eval/tests -q
.\venv\Scripts\python.exe -B -m ruff check --config eval/ruff.toml eval agents/ticket_handler.py agents/supervisor.py api/main.py mcp
.\venv\Scripts\python.exe -B -m eval.run --verify eval/runs/ticket-mcp-v1
```

To create another run, choose a new ID and use `eval/contracts/ticket-mcp-regression-v1.json`. The verifier `python -m eval.verify_ticket_mcp --run-id <fresh-id> --test-log <successful-full-unittest-log>` refuses an existing destination. Keep transient test logs outside `eval/` to avoid changing harness identity during a run.

## Remaining risks / next phase

1. **No login authentication.** API `user_id` is client-supplied. Out-of-band here means outside model/tool arguments, not cryptographic verification of the human. An attacker impersonating the API owner is still possible. Session/history endpoints also require a trusted identity boundary.
2. This is the project's existing **in-process JSON-RPC adapter**, not proof of standard MCP remote transport / handshake interoperability.
3. Repository data is still in memory; it does not survive restart and is not shared across workers.
4. No idempotency, durable execution ledger, write reconciliation, general permission policy, business eligibility checks, real risk service, or human approval.
5. `update` remains unsupported. Other demo MCP tools remain demo implementations.
6. Graph state still omits detailed `ticket_action_result`, as before; user-facing business replies are preserved, but structured action observability needs a separate phase.
7. Existing RAG quality claims remain limited to the small synthetic reviewed development set. No new Recall/MRR or safety-quality metrics were computed.

Next priority: trusted API identity and session ownership, followed by durable Ticket storage and idempotent writes. These should be separate changes with separate before/after contracts.

Suggested commit: `feat(ticket): execute validated actions through protected local tools`
