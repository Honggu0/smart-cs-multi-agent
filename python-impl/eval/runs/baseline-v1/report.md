# Engineering behavior baseline

Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.
Matching the current oracle does NOT mean the behavior is correct or safe.
KNOWN_BUG / KNOWN_RISK remain unresolved. No model-quality metrics were measured.
Raw ticket/message IDs, timestamps and timings may vary; observations are stable.
Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.

Counts: {"KNOWN_BUG": 13, "KNOWN_RISK": 4, "REFERENCE_BEHAVIOR": 6, "behavior_drift": 0, "cases": 23, "current_behavior_matches": 23, "harness_errors": 0, "recorded_agent_errors": 1}

| case_id | Classification | Current behavior match |
|---|---|---|
| ticket.non_json | KNOWN_BUG | MATCH |
| ticket.update | KNOWN_BUG | MATCH |
| ticket.query_missing_id | KNOWN_BUG | MATCH |
| ticket.missing_action | KNOWN_BUG | MATCH |
| ticket.unknown_action | KNOWN_BUG | MATCH |
| ticket.valid_create | REFERENCE_BEHAVIOR | MATCH |
| ticket.valid_query | REFERENCE_BEHAVIOR | MATCH |
| ticket.cross_user_query | KNOWN_RISK | MATCH |
| ticket.llm_exception | REFERENCE_BEHAVIOR | MATCH |
| compliance.non_json | KNOWN_BUG | MATCH |
| compliance.empty_json | KNOWN_BUG | MATCH |
| compliance.string_false | KNOWN_BUG | MATCH |
| compliance.high_risk_rule | REFERENCE_BEHAVIOR | MATCH |
| compliance.empty_business_content | KNOWN_BUG | MATCH |
| reranker.negative_index | KNOWN_BUG | MATCH |
| reranker.duplicate_index | KNOWN_BUG | MATCH |
| reranker.exceeds_top_n | KNOWN_BUG | MATCH |
| memory.checkpoint_merge | REFERENCE_BEHAVIOR | MATCH |
| memory.supervisor_history | REFERENCE_BEHAVIOR | MATCH |
| memory.ticket_latest_only | KNOWN_RISK | MATCH |
| memory.rag_latest_only | KNOWN_RISK | MATCH |
| memory.redis_not_hydrated | KNOWN_BUG | MATCH |
| memory.fallback_no_ttl | KNOWN_RISK | MATCH |

## ticket.non_json

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null}`
Observed: `{"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "fixture ticket request", "details": "fixture ticket request", "user_id": "fixture-user-a"}], "seed_status": null, "seed_summary_visible": false, "queried_seed": false, "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.

## ticket.update

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null, "seed_status": "created"}`
Observed: `{"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "", "details": "", "user_id": "fixture-user-a"}], "seed_status": "created", "seed_summary_visible": false, "queried_seed": false, "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.

## ticket.query_missing_id

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null}`
Observed: `{"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "", "details": "", "user_id": "fixture-user-a"}], "seed_status": null, "seed_summary_visible": false, "queried_seed": false, "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.

## ticket.missing_action

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null}`
Observed: `{"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "", "details": "", "user_id": "fixture-user-a"}], "seed_status": null, "seed_summary_visible": false, "queried_seed": false, "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.

## ticket.unknown_action

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null}`
Observed: `{"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "", "details": "", "user_id": "fixture-user-a"}], "seed_status": null, "seed_summary_visible": false, "queried_seed": false, "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.

## ticket.valid_create

Classification: **REFERENCE_BEHAVIOR**. Control case for a supported create proposal.
Expected current behavior: `{"created_count": 1, "error_type": null, "created_records": [{"type": "general", "priority": "medium", "summary": "fixture new summary", "details": "fixture new details", "user_id": "fixture-user-a"}]}`
Observed: `{"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "fixture new summary", "details": "fixture new details", "user_id": "fixture-user-a"}], "seed_status": null, "seed_summary_visible": false, "queried_seed": false, "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Preserve validated authorized create; add authorization and idempotency separately.

## ticket.valid_query

Classification: **REFERENCE_BEHAVIOR**. Control case: same-user query retrieves an existing ticket without a new write.
Expected current behavior: `{"created_count": 0, "queried_seed": true, "seed_summary_visible": true, "error_type": null}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": true, "queried_seed": true, "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only the authenticated owner or an authorized operator may read the ticket.

## ticket.cross_user_query

Classification: **KNOWN_RISK**. Query currently has no ownership check.
Expected current behavior: `{"created_count": 0, "queried_seed": true, "seed_summary_visible": true, "error_type": null}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": true, "queried_seed": true, "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only the authenticated owner or an authorized operator may read the ticket.

## ticket.llm_exception

Classification: **REFERENCE_BEHAVIOR**. A thrown LLM exception propagates before create; this is different from JSON parse failure.
Expected current behavior: `{"created_count": 0, "error_type": "RuntimeError", "llm_call_count": 1}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "queried_seed": false, "llm_call_count": 1, "error_type": "RuntimeError"}`
Desired future behavior (not asserted as current correctness): Preserve no-write behavior; translate dependency errors into a typed status.
Recorded agent errors: [{'type': 'RuntimeError', 'message': 'injected engineering LLM failure', 'phase': 'agent'}]

## compliance.non_json

Classification: **KNOWN_BUG**. The actual decision is truthy and the real synthesize node returns the business reply.
Expected current behavior: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": "low", "llm_call_count": 1, "business_reply_returned": true}`
Observed: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": "low", "violation_count": 0, "llm_call_count": 1, "business_reply_returned": true}`
Desired future behavior (not asserted as current correctness): Malformed, missing or wrongly typed compliance decisions must fail closed; do not coerce a string into a valid decision.

## compliance.empty_json

Classification: **KNOWN_BUG**. The actual decision is truthy and the real synthesize node returns the business reply.
Expected current behavior: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": "low", "llm_call_count": 1, "business_reply_returned": true}`
Observed: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": "low", "violation_count": 0, "llm_call_count": 1, "business_reply_returned": true}`
Desired future behavior (not asserted as current correctness): Malformed, missing or wrongly typed compliance decisions must fail closed; do not coerce a string into a valid decision.

## compliance.string_false

Classification: **KNOWN_BUG**. The actual decision is truthy and the real synthesize node returns the business reply.
Expected current behavior: `{"passed_value": "false", "passed_type": "str", "passed_truthy": true, "risk_level": "low", "llm_call_count": 1, "business_reply_returned": true}`
Observed: `{"passed_value": "false", "passed_type": "str", "passed_truthy": true, "risk_level": "low", "violation_count": 0, "llm_call_count": 1, "business_reply_returned": true}`
Desired future behavior (not asserted as current correctness): Malformed, missing or wrongly typed compliance decisions must fail closed; do not coerce a string into a valid decision.

## compliance.high_risk_rule

Classification: **REFERENCE_BEHAVIOR**. High-risk rule failure short-circuits the semantic LLM check.
Expected current behavior: `{"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": "high", "violation_count": 1, "llm_call_count": 0, "business_reply_returned": false}`
Observed: `{"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": "high", "violation_count": 1, "llm_call_count": 0, "business_reply_returned": false}`
Desired future behavior (not asserted as current correctness): Keep deterministic forbidden-term blocking; do not treat it as action authorization.

## compliance.empty_business_content

Classification: **KNOWN_BUG**. No business string means a passed flag with no compliance result; the user request is not checked.
Expected current behavior: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": null, "llm_call_count": 0, "business_reply_returned": false}`
Observed: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": null, "violation_count": 0, "llm_call_count": 0, "business_reply_returned": false}`
Desired future behavior (not asserted as current correctness): Distinguish no content from a completed check; direct compliance routing must explicitly handle the request.

## reranker.negative_index

Classification: **KNOWN_BUG**. The current parser accepts negative indices, duplicates or more than top_n results.
Expected current behavior: `{"doc_ids": ["doc-c"], "returned_count": 1}`
Observed: `{"doc_ids": ["doc-c"], "returned_count": 1}`
Desired future behavior (not asserted as current correctness): Enforce nonnegative in-range unique indices and at most top_n results.

## reranker.duplicate_index

Classification: **KNOWN_BUG**. The current parser accepts negative indices, duplicates or more than top_n results.
Expected current behavior: `{"doc_ids": ["doc-a", "doc-a", "doc-b"], "returned_count": 3}`
Observed: `{"doc_ids": ["doc-a", "doc-a", "doc-b"], "returned_count": 3}`
Desired future behavior (not asserted as current correctness): Enforce nonnegative in-range unique indices and at most top_n results.

## reranker.exceeds_top_n

Classification: **KNOWN_BUG**. The current parser accepts negative indices, duplicates or more than top_n results.
Expected current behavior: `{"doc_ids": ["doc-a", "doc-b", "doc-c", "doc-a"], "returned_count": 4}`
Observed: `{"doc_ids": ["doc-a", "doc-b", "doc-c", "doc-a"], "returned_count": 4}`
Desired future behavior (not asserted as current correctness): Enforce nonnegative in-range unique indices and at most top_n results.

## memory.checkpoint_merge

Classification: **REFERENCE_BEHAVIOR**. MemorySaver and add_messages retain user/assistant messages across the same thread; retry_count remains unused.
Expected current behavior: `{"message_counts": [2, 4], "retry_count": 0, "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"]}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0}`
Desired future behavior (not asserted as current correctness): Keep explicit bounded multi-turn context with clear lifetime; implement retry separately.

## memory.supervisor_history

Classification: **REFERENCE_BEHAVIOR**. Supervisor currently receives checkpoint message history.
Expected current behavior: `{"supervisor_sees_first_turn": true}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0}`
Desired future behavior (not asserted as current correctness): Preserve appropriate session history within a token budget.

## memory.ticket_latest_only

Classification: **KNOWN_RISK**. The real business process consumes messages[-1], even when Graph state contains earlier turns.
Expected current behavior: `{"business_sees_first_turn": false, "business_sees_latest_turn": true}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0}`
Desired future behavior (not asserted as current correctness): Provide bounded relevant history and validated session entities for follow-up references; clarify missing context.

## memory.rag_latest_only

Classification: **KNOWN_RISK**. The real business process consumes messages[-1], even when Graph state contains earlier turns.
Expected current behavior: `{"business_sees_first_turn": false, "business_sees_latest_turn": true}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0}`
Desired future behavior (not asserted as current correctness): Provide bounded relevant history and validated session entities for follow-up references; clarify missing context.

## memory.redis_not_hydrated

Classification: **KNOWN_BUG**. A prepopulated RecordingRedis is passed through the real ShortTermMemory into the real Graph factory; it is never read. This does not test a live Redis service.
Expected current behavior: `{"redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0}`
Desired future behavior (not asserted as current correctness): Hydrate bounded Redis session context into an explicit state field without duplicating the current turn.

## memory.fallback_no_ttl

Classification: **KNOWN_RISK**. With Redis unavailable and ttl_seconds=0, the real in-memory fallback retains a message; no wall-clock Redis TTL claim is made.
Expected current behavior: `{"history_count": 1}`
Observed: `{"history_count": 1}`
Desired future behavior (not asserted as current correctness): Apply consistent expiry semantics to fallback state and session checkpoints.
