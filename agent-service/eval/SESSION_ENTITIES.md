# Phase 10: Structured session references

## Audit and scope

Before this change, reasoning received the current request and bounded Redis history.
IntentResult.entities accepted arbitrary scalar keys; its prompt mentioned order numbers
but did not prescribe order_id or ticket_id. Intent metadata was not persisted as active
references. Supervisor's actual WorkingMemory update contained only last_intent.
WorkingMemory is session-scoped and process-local, despite its older single-request
docstring. Ticket analyzed a ticket_id again each turn; RAG rewrite interpreted raw
history without a separate entity contract.

Production changes are limited to memory/entities.py and agents/{supervisor,
intent_router,ticket_handler,knowledge_rag}.py. Intent prompt changes prescribe the
three reference keys only; taxonomy and routing instructions remain unchanged.
Ticket execution/ownership and RAG retrieval/reranking/generation are unchanged.

## Runtime and contract

```text
hydrate_context: Redis bounded history + WorkingMemory structured references
  → IntentRouter (existing one LLM call)
  → Intent Gate success branch: deterministic update_session_entities
  → unchanged Supervisor policy
  → Ticket proposal / RAG rewrite: separate Active session entities section
```

The Gate wrapper preserves graph topology, conditional routing, trace sequence and
clarification behavior. Invalid Intent skips updates. The updater revalidates the
complete IntentDecision at its boundary and calls no model, database or tool.

| Intent key | Session field |
|---|---|
| order_id | active_order_id |
| ticket_id | active_ticket_id |
| current_topic | current_topic |

Values must be strict strings, nonblank, at most 128 characters, with no Unicode
control/format characters. Identifiers additionally forbid whitespace; topics may
contain spaces. Each field is independently validated, so invalid fields cannot
erase valid old references or discard other valid new fields. Missing/null values
do not clear. Unknown aliases (including `order`) and business fact keys are ignored.
These are syntax bounds, not proof of a real business identifier or safe model output.
SessionEntities itself forbids extra fields; the mapping deliberately ignores unknown
Intent keys rather than changing the existing Intent taxonomy/schema.

WorkingMemory stores values under session_entities, alongside unchanged last_intent.
Each request hydrates only its session, overriding stale checkpoint entity state.
State adds session_entities, session_entities_session_id and entity_updated_fields.
The prompt renderer refuses mismatched session bindings and validates values again.
Only changed accepted fields generate a WorkingMemory update. Value-only persistence
avoids introducing turn counters/timestamps; entity_updated_fields is request metadata.
No full conversation history is copied into WorkingMemory. Redis history's existing
budget/dedup remains unchanged; structured references have a separate fixed bound
of three values, each at most 128 characters, plus a fixed prompt explanation.

Prompt precedence is current explicit reference > active reference > inference from
history. The updater replaces old references with new valid Intent values before the
business prompt. The model must still correctly extract and use those values; this
phase does not enforce an Action Proposal's semantic agreement with the query.

References never establish existence, ownership, permission, status, or refund
eligibility. Ticket Store still denies another owner's ticket even when its ID is
an active reference. An empty context injects no entity; it does not guarantee an
LLM will never hallucinate a ticket ID. Intent routing still consumes its existing
current query/raw history; only downstream Ticket/RAG consume active references.

## Evaluation and reproducibility

session_entity_cases.jsonl contains 15 synthetic engineering cases with explicit
pre-change oracles. Fixtures/FakeLLM are not model quality datasets. Every HTTP-like
turn in this adapter creates a new graph with checkpointing disabled, while retaining
the same WorkingMemory and ShortTermMemory instances. This proves cross-request
recovery does not depend on checkpoint continuity. The updater's actual boundary is
instrumented for LLM call deltas, and total call count is separately compared.

The first pre-change capture, session-entities-before-v1, has 13 observation mismatches:
the adapter incorrectly read TicketActionResult from Graph state, which deliberately
drops that undeclared field. This failed artifact is preserved. The adapter was fixed
to capture the real TicketHandler.process result, with no fixture/production change.
session-entities-before-v2 is the valid 15/15 baseline and comparison source.

session-entities-v1: 11 intentional_behavior_change, 4 unchanged, 0 unexpected_regression.
Five additional runs preserve all 97 preceding observations: fault (23), hydration
(15), Graph integration (9), policy (9), and Intent component (41). Historical drift
against original fixtures remains visible; it is not a new regression.
Schema/unit/Graph tests additionally cover invalid full decisions, strict values,
unknown business fields, absent session IDs, session-binding rejection, stale foreign
checkpoint state, unchanged values, clear/restart behavior and ownership denial.

```powershell
./venv/Scripts/python.exe -B -m unittest discover -s eval/tests -q
./venv/Scripts/python.exe -B -m eval.run --verify eval/runs/session-entities-v1
# Replays always require a NEW run-id; never overwrite a frozen directory.
./venv/Scripts/python.exe -B -m eval.run --run-id session-entities-replay-NEW --fixture eval/fixtures/session_entity_cases.jsonl --comparison-contract eval/contracts/session-entities-v1.json
```

Raw prompts, decisions, real Agent returns, updated state, errors and allowlisted
environment metadata are saved by the harness. Fixtures use synthetic IDs/content;
no secrets are read or included. Artifact SHA256 verification and before/after source
scope checks are recorded separately in session-entities-validation-checks.json.

## Remaining limits

- Entities still come from model extraction and can be semantically wrong; no per-entity confidence.
- Entity state remains process-local, without Redis durability, TTL alignment or cross-worker sharing.
- WorkingMemory.clear removes references; Redis expiration alone does not clear WorkingMemory references.
- Read/merge/write is not atomic across concurrent requests; session update races remain.
- No context sufficiency checker, summary, profile memory, or semantic memory is introduced.
- Session ID access authorization and trusted user identity remain outside this change.
- Business facts require Store/Tool verification; references and prompt warnings do not solve prompt injection.
- No real model extraction quality, Recall, MRR, answer accuracy or latency improvement is claimed.
