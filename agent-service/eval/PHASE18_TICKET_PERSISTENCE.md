# Phase 18 — Durable local Ticket repository

## Scope and contract

API startup now registers Ticket tools backed by SQLite, after authentication
configuration has passed validation. The default file is
`<project>/.local/tickets.sqlite3`; `TICKET_DB_PATH` can select another local file.
The existing in-memory repository remains an explicit library/test fixture;
standalone Graph users must inject a durable tool client themselves.

No Agent, Prompt, routing, Compliance, RAG, Memory, authorization rule or production
dependency changed. `TicketRepository` describes only the existing create/query
interface. Unsupported Agent updates remain unsupported.

Each repository operation closes its connection. Inserts use parameterized SQL
inside a transaction and return only after commit. A collision raises instead of
overwriting an existing Ticket. Owner checks run at the repository boundary before
returning content. Existing Ticket fields and statuses are preserved.

The repository validates schema version/columns at startup. Corrupt databases,
unsupported schemas and inaccessible paths fail startup; they are neither reset
nor replaced by an in-memory store. Existing process-memory Tickets cannot be
recovered retrospectively. An empty database is created on first startup.

## Evidence

- `ticket-persistence-before-v1`: frozen preceding 23-case engineering behavior.
- `ticket-persistence-v1`: the same 23 cases, unchanged, no unexpected regression.
- `ticket-persistence-durable-v1`: all nine Ticket Agent cases executed against
  isolated SQLite repositories through actual local tool handlers, plus reopen
  recovery characterization. Restart changes `not_found` to `success`; cross-owner
  access remains `forbidden`.
- `eval/tests/test_ticket_persistence.py`: separate Python process recovery,
  owner isolation, transaction rollback, collision preservation, SQL parameter
  handling, invalid/corrupt schema rejection, Tool client reopen and API lifespan
  injection. Model responses are synthetic; these are engineering checks.

Frozen historical runs and their original characterization fixtures are retained.
New comparison contracts explicitly allow only this phase's production files.
No retrieval quality metrics are recomputed.

Final verification: 344 unittest cases ran, 343 passed and one optional dependency
test was skipped. Ruff lint and format checks passed. Real offline BGE startup
was operational using isolated temporary SQLite/FAISS files, with zero business
LLM calls and zero deterministic embedding calls. The verification artifact
`ticket-persistence-verification-v1` seals the full test output and verifies 86
preceding immutable runs. Production SHA256:
`96f3d320232d24d1a67a75a2b25cb626b795106c6bbc57d82263f3fd762916ce`.

## Operational limits

SQLite targets one local service on a local filesystem. Blocking SQL operations
have a five-second lock timeout; load, network filesystems and concurrent schema
initialization are not a demonstrated deployment topology. Keep the database path
stable across restarts. For a local backup, stop the app and copy the database to a
protected location; verify a restored copy before replacing the active file.

There is no idempotency yet: resubmitting a successful create can create another
Ticket. A tool failure after commit still has an unknown outcome, and is not
automatically retried. Six-hex-digit Ticket suffix collisions fail rather than
overwrite; no new identifier scheme was introduced. Database encryption, backup
automation, migrations beyond schema v1 and remote MCP transport remain separate
work. Chat Redis fallback and MemorySaver remain process-local in their existing
failure/deployment modes.

Suggested commit: `feat(ticket): persist local tickets with SQLite restart recovery`.
