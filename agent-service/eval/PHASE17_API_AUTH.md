# Phase 17 — Local-demo identity and session isolation

User acceptance target: a complete locally demonstrable project, with real execution paths, persistence, basic authentication, tests, and startup documentation. This phase completes authentication only; it does not claim completion of persistence or the overall project.

## Root cause and baseline

`api.main.chat/chat_stream` used client-supplied `user_id` as Graph identity. Redis and MemorySaver were addressed by client-supplied `session_id`. `/api/history/{session_id}` read history without authentication or ownership checks. Protecting only the Ticket tool was therefore insufficient.

Before changing production, frozen evidence was captured in:

- `api-auth-before-v1`: 23 original engineering cases, matching Phase 16.
- `api-auth-boundary-before-v1`: four real HTTP route characterizations with synthetic requests and controlled Graph/Memory boundaries. All four returned 200; unauthenticated/cross-owner history exposed the synthetic marker, and body identity could reach the Graph.

## New contract

1. Provisioned high-entropy Bearer tokens map to server-side principals. Server config stores SHA256 token digests rather than original tokens. Fixed-size digests are compared using `hmac.compare_digest`.
2. `user_id` is optional compatibility input and must match the authenticated principal if supplied. It never selects the Graph principal.
3. A fresh session ID is a random nonce plus HMAC-SHA256 bound to the principal. Owner and signature are checked before Redis reads/writes, Graph invocation, checkpoint access, or creation of an SSE response. Same-owner sessions remain resumable across a config reload with the same signing key.
4. Other-owner, modified, empty, and legacy unsigned session IDs fail with 403. Old sessions are not silently assigned an owner.
5. All sensitive API routes require authentication; health and static assets remain public. CORS no longer allows arbitrary origins with credentials.
6. Missing/invalid auth config fails closed. Diagnostic errors do not expose config contents, and the app checks configuration before Graph startup.
7. Ticket action, ownership, business prompts, routing policy, Compliance, RAG, Memory algorithms and dependencies are unchanged.

The browser accepts a token, verifies `/api/me`, and keeps it only in current page memory. Identity changes/logout clear displayed conversation/history/session state. The old generated localStorage user ID no longer determines authority.

## Files

Production/config/frontend:

- New `api/auth.py`.
- Updated `api/main.py`.
- New `scripts/setup_local_auth.py`.
- Updated `frontend/index.html`, `frontend/app.js`, `frontend/styles.css`.
- Updated `.env.example` with authentication file documentation and a loopback example.
- New `.gitignore` excludes local credentials, environment, runtime state and transient logs. The user's real `.env` was not edited.
- New local-only `.local/auth.json` and `.local/demo-credentials.json` were provisioned exclusively; their contents are excluded from source identities and Eval evidence.

Evaluation:

- New `eval/fixtures/auth.py`, `eval/tests/test_api_auth.py`, `eval/api_auth_boundary.py`, `eval/local_app_smoke.py`, `eval/verify_api_auth.py`.
- `eval/run.py` now includes executable `scripts/*.py` in production identity.
- New seven `api-auth-*.json` regression contracts. Old contracts, fixtures, Gold and frozen runs remain intact.
- Existing component tests reference the new explicitly scoped contracts. API integration and hydration tests now supply a synthetic authenticated principal and signed session; their original reasoning/context assertions remain.
- New `LOCAL_DEMO.md` and updated `DEVELOPMENT_STATUS.md`.

## Behavior diff

| Case | Before | After |
|---|---|---|
| unauthenticated chat | 200, body user passed to Graph | 401, no Graph or Memory access |
| unauthenticated history | 200, private marker visible | 401, no history read |
| user B token claiming user A | 200, user A passed to Graph | 403, no Graph or Memory access |
| user B reading user A session | 200, private marker visible | 403, no history read |
| same owner resume | accepted without trust boundary | accepted with principal and valid signed session |
| valid Ticket create/query | previous strict contract | same strict contract, identity comes from token |

`api-auth-boundary-v1` freezes the four intentional HTTP behavior changes. `api-auth-v1` confirms all 23 original Agent engineering observations unchanged, zero unexpected regressions and zero harness errors. Previous known-bug characterization remains visible in historical reports; baseline-v1 is not rewritten.

## Tests

- Full suite: **335 run, 334 passed, 1 skipped**. The skip is the existing opt-in live semantic unit test.
- Fifteen new tests cover credential/config validation, exclusive provisioning, session owner/signature/rotation, sensitive routes, principal spoofing, REST continuation, real Graph SSE, real Ticket owner enforcement via authenticated HTTP, and no raw-tool bypass.
- Ruff lint and formatting checks pass. `node --check frontend/app.js` passes.
- `api-auth-verification-v1` seals the full test log, before/after observations and historical artifact integrity checks.

## Real runtime evidence

`local-app-auth-semantic-smoke-v2` ran the actual application lifespan in `.venv-rag-runtime`, using the existing local BGE directory, temporary FAISS storage, and provisioned local auth config.

- Runtime: operational; real SentenceTransformers CPU; provider/index dimension 1024.
- Three demo knowledge documents embedded; real semantic search completed.
- HTTP: health 200; no-token `/api/me` 401; authenticated `/api/me` 200; authenticated tools 200; frontend 200.
- Outbound network blocked; business LLM calls 0; deterministic provider calls 0.
- Credential values were not captured. No Recall/MRR or model-quality metrics were computed.

Both startup executions succeeded. The first smoke artifact used generic engineering environment labels (`FakeLLM`, `dotenv_loaded=false`) despite actual app initialization; it remains immutable. Version 2 corrects those metadata labels and is the authoritative startup record.

Current production identity: `1b273ab492e4e55d4c5a72a92289bc88d3299142326274d41cba67357f0d99fe`.

## Invariants and limits

Unauthorized API requests cannot reach history, Redis writes, Graph checkpoints or Ticket execution. A user cannot become another principal by choosing a body user ID or another owner's session ID. Session signature validation is deterministic and uses no LLM.

This is local-demo token authentication, not a password service or enterprise identity platform. There is no automatic token expiry, online revocation, RBAC, or MFA. Config changes require restart; signing-key rotation invalidates old session IDs. Plain HTTP is limited to loopback in the documented launch command. Windows ACL hardening and browser visual/manual acceptance were not claimed.

Ticket persistence and idempotency are still absent. Redis fallback TTL/restart limitations and process-scoped checkpoints remain. No production routing, retrieval, Gold, quality metrics, remote MCP transport or Planner changes were made.

Next single-variable phase: SQLite Ticket persistence and reopen/restart recovery tests. Idempotency should follow separately.

Suggested commit: `feat(auth): authenticate local users and bind sessions to owners`
