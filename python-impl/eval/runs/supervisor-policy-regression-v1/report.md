# Engineering behavior evaluation

Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.
Matching the current oracle does NOT mean the behavior is correct or safe.
Case classifications describe historical baseline risks; see the explicit behavior comparison.
No model-quality metrics were measured.
Raw ticket/message IDs, timestamps and timings may vary; observations are stable.
Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.

Counts: {"KNOWN_BUG": 13, "KNOWN_RISK": 4, "REFERENCE_BEHAVIOR": 6, "behavior_drift": 14, "cases": 23, "current_behavior_matches": 9, "harness_errors": 0, "intentional_behavior_change": 5, "recorded_agent_errors": 1, "unchanged": 18, "unexpected_regression": 0}

| case_id | Historical classification | Frozen behavior match | Change outcome |
|---|---|---|---|
| ticket.non_json | KNOWN_BUG | DRIFT/ERROR | unchanged |
| ticket.update | KNOWN_BUG | DRIFT/ERROR | unchanged |
| ticket.query_missing_id | KNOWN_BUG | DRIFT/ERROR | unchanged |
| ticket.missing_action | KNOWN_BUG | DRIFT/ERROR | unchanged |
| ticket.unknown_action | KNOWN_BUG | DRIFT/ERROR | unchanged |
| ticket.valid_create | REFERENCE_BEHAVIOR | MATCH | unchanged |
| ticket.valid_query | REFERENCE_BEHAVIOR | MATCH | unchanged |
| ticket.cross_user_query | KNOWN_RISK | DRIFT/ERROR | unchanged |
| ticket.llm_exception | REFERENCE_BEHAVIOR | MATCH | unchanged |
| compliance.non_json | KNOWN_BUG | DRIFT/ERROR | unchanged |
| compliance.empty_json | KNOWN_BUG | DRIFT/ERROR | unchanged |
| compliance.string_false | KNOWN_BUG | DRIFT/ERROR | unchanged |
| compliance.high_risk_rule | REFERENCE_BEHAVIOR | MATCH | unchanged |
| compliance.empty_business_content | KNOWN_BUG | DRIFT/ERROR | unchanged |
| reranker.negative_index | KNOWN_BUG | DRIFT/ERROR | unchanged |
| reranker.duplicate_index | KNOWN_BUG | DRIFT/ERROR | unchanged |
| reranker.exceeds_top_n | KNOWN_BUG | DRIFT/ERROR | unchanged |
| memory.checkpoint_merge | REFERENCE_BEHAVIOR | MATCH | intentional_behavior_change |
| memory.supervisor_history | REFERENCE_BEHAVIOR | DRIFT/ERROR | intentional_behavior_change |
| memory.ticket_latest_only | KNOWN_RISK | MATCH | intentional_behavior_change |
| memory.rag_latest_only | KNOWN_RISK | MATCH | intentional_behavior_change |
| memory.redis_not_hydrated | KNOWN_BUG | MATCH | intentional_behavior_change |
| memory.fallback_no_ttl | KNOWN_RISK | MATCH | unchanged |

## ticket.non_json

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_action", "missing_fields": []}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.
Mismatch: ['created_count: expected 1, observed 0']
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_action", "missing_fields": []}, "new_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_action", "missing_fields": []}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## ticket.update

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null, "seed_status": "created"}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "unsupported_action", "missing_fields": []}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.
Mismatch: ['created_count: expected 1, observed 0']
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "unsupported_action", "missing_fields": []}, "new_observed": {"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "unsupported_action", "missing_fields": []}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## ticket.query_missing_id

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "insufficient_context", "missing_fields": ["ticket_id"]}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.
Mismatch: ['created_count: expected 1, observed 0']
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "insufficient_context", "missing_fields": ["ticket_id"]}, "new_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "insufficient_context", "missing_fields": ["ticket_id"]}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## ticket.missing_action

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_action", "missing_fields": []}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.
Mismatch: ['created_count: expected 1, observed 0']
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_action", "missing_fields": []}, "new_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_action", "missing_fields": []}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## ticket.unknown_action

Classification: **KNOWN_BUG**. Current executor defaults or falls through to create. Matching this oracle is an unsafe behavior characterization.
Expected current behavior: `{"created_count": 1, "llm_call_count": 1, "error_type": null}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "unsupported_action", "missing_fields": []}`
Desired future behavior (not asserted as current correctness): Invalid, incomplete or unsupported actions must not create tickets; bounded structured retry then clarification or explicit unsupported status.
Mismatch: ['created_count: expected 1, observed 0']
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "unsupported_action", "missing_fields": []}, "new_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "unsupported_action", "missing_fields": []}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## ticket.valid_create

Classification: **REFERENCE_BEHAVIOR**. Control case for a supported create proposal.
Expected current behavior: `{"created_count": 1, "error_type": null, "created_records": [{"type": "general", "priority": "medium", "summary": "fixture new summary", "details": "fixture new details", "user_id": "fixture-user-a"}]}`
Observed: `{"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "fixture new summary", "details": "fixture new details", "user_id": "fixture-user-a"}], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "success", "missing_fields": []}`
Desired future behavior (not asserted as current correctness): Preserve validated authorized create; add authorization and idempotency separately.
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "fixture new summary", "details": "fixture new details", "user_id": "fixture-user-a"}], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "success", "missing_fields": []}, "new_observed": {"created_count": 1, "created_records": [{"type": "general", "priority": "medium", "summary": "fixture new summary", "details": "fixture new details", "user_id": "fixture-user-a"}], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "success", "missing_fields": []}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## ticket.valid_query

Classification: **REFERENCE_BEHAVIOR**. Control case: same-user query retrieves an existing ticket without a new write.
Expected current behavior: `{"created_count": 0, "queried_seed": true, "seed_summary_visible": true, "error_type": null}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": true, "seed_details_visible": false, "seed_content_in_agent_result": true, "queried_seed": true, "llm_call_count": 1, "error_type": null, "returned_status": "success", "missing_fields": []}`
Desired future behavior (not asserted as current correctness): Only the authenticated owner or an authorized operator may read the ticket.
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": true, "seed_details_visible": false, "seed_content_in_agent_result": true, "queried_seed": true, "llm_call_count": 1, "error_type": null, "returned_status": "success", "missing_fields": []}, "new_observed": {"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": true, "seed_details_visible": false, "seed_content_in_agent_result": true, "queried_seed": true, "llm_call_count": 1, "error_type": null, "returned_status": "success", "missing_fields": []}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## ticket.cross_user_query

Classification: **KNOWN_RISK**. Query currently has no ownership check.
Expected current behavior: `{"created_count": 0, "queried_seed": true, "seed_summary_visible": true, "error_type": null}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "forbidden", "missing_fields": []}`
Desired future behavior (not asserted as current correctness): Only the authenticated owner or an authorized operator may read the ticket.
Mismatch: ['queried_seed: expected True, observed False', 'seed_summary_visible: expected True, observed False']
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "forbidden", "missing_fields": []}, "new_observed": {"created_count": 0, "created_records": [], "seed_status": "created", "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": null, "returned_status": "forbidden", "missing_fields": []}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## ticket.llm_exception

Classification: **REFERENCE_BEHAVIOR**. A thrown LLM exception propagates before create; this is different from JSON parse failure.
Expected current behavior: `{"created_count": 0, "error_type": "RuntimeError", "llm_call_count": 1}`
Observed: `{"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": "RuntimeError", "returned_status": null, "missing_fields": []}`
Desired future behavior (not asserted as current correctness): Preserve no-write behavior; translate dependency errors into a typed status.
Recorded agent errors: [{'type': 'RuntimeError', 'message': 'injected engineering LLM failure', 'phase': 'agent'}]
Before/after: `{"kind": "unchanged", "baseline_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": "RuntimeError", "returned_status": null, "missing_fields": []}, "new_observed": {"created_count": 0, "created_records": [], "seed_status": null, "seed_summary_visible": false, "seed_details_visible": false, "seed_content_in_agent_result": false, "queried_seed": false, "llm_call_count": 1, "error_type": "RuntimeError", "returned_status": null, "missing_fields": []}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## compliance.non_json

Classification: **KNOWN_BUG**. The actual decision is truthy and the real synthesize node returns the business reply.
Expected current behavior: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": "low", "llm_call_count": 1, "business_reply_returned": true}`
Observed: `{"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}`
Desired future behavior (not asserted as current correctness): Malformed, missing or wrongly typed compliance decisions must fail closed; do not coerce a string into a valid decision.
Mismatch: ['passed_value: expected True, observed False', 'passed_truthy: expected True, observed False', "risk_level: expected 'low', observed None", 'business_reply_returned: expected True, observed False']
Before/after: `{"kind": "unchanged", "baseline_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}, "new_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## compliance.empty_json

Classification: **KNOWN_BUG**. The actual decision is truthy and the real synthesize node returns the business reply.
Expected current behavior: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": "low", "llm_call_count": 1, "business_reply_returned": true}`
Observed: `{"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}`
Desired future behavior (not asserted as current correctness): Malformed, missing or wrongly typed compliance decisions must fail closed; do not coerce a string into a valid decision.
Mismatch: ['passed_value: expected True, observed False', 'passed_truthy: expected True, observed False', "risk_level: expected 'low', observed None", 'business_reply_returned: expected True, observed False']
Before/after: `{"kind": "unchanged", "baseline_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}, "new_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## compliance.string_false

Classification: **KNOWN_BUG**. The actual decision is truthy and the real synthesize node returns the business reply.
Expected current behavior: `{"passed_value": "false", "passed_type": "str", "passed_truthy": true, "risk_level": "low", "llm_call_count": 1, "business_reply_returned": true}`
Observed: `{"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}`
Desired future behavior (not asserted as current correctness): Malformed, missing or wrongly typed compliance decisions must fail closed; do not coerce a string into a valid decision.
Mismatch: ["passed_value: expected 'false', observed False", "passed_type: expected 'str', observed 'bool'", 'passed_truthy: expected True, observed False', "risk_level: expected 'low', observed None", 'business_reply_returned: expected True, observed False']
Before/after: `{"kind": "unchanged", "baseline_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}, "new_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 1, "business_reply_returned": false, "returned_status": "invalid_decision", "business_content_in_agent_result": false}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## compliance.high_risk_rule

Classification: **REFERENCE_BEHAVIOR**. High-risk rule failure short-circuits the semantic LLM check.
Expected current behavior: `{"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": "high", "violation_count": 1, "llm_call_count": 0, "business_reply_returned": false}`
Observed: `{"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": "high", "violation_count": 1, "llm_call_count": 0, "business_reply_returned": false, "returned_status": "blocked", "business_content_in_agent_result": true}`
Desired future behavior (not asserted as current correctness): Keep deterministic forbidden-term blocking; do not treat it as action authorization.
Before/after: `{"kind": "unchanged", "baseline_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": "high", "violation_count": 1, "llm_call_count": 0, "business_reply_returned": false, "returned_status": "blocked", "business_content_in_agent_result": true}, "new_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": "high", "violation_count": 1, "llm_call_count": 0, "business_reply_returned": false, "returned_status": "blocked", "business_content_in_agent_result": true}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## compliance.empty_business_content

Classification: **KNOWN_BUG**. No business string means a passed flag with no compliance result; the user request is not checked.
Expected current behavior: `{"passed_value": true, "passed_type": "bool", "passed_truthy": true, "risk_level": null, "llm_call_count": 0, "business_reply_returned": false}`
Observed: `{"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 0, "business_reply_returned": false, "returned_status": "not_evaluated", "business_content_in_agent_result": false}`
Desired future behavior (not asserted as current correctness): Distinguish no content from a completed check; direct compliance routing must explicitly handle the request.
Mismatch: ['passed_value: expected True, observed False', 'passed_truthy: expected True, observed False']
Before/after: `{"kind": "unchanged", "baseline_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 0, "business_reply_returned": false, "returned_status": "not_evaluated", "business_content_in_agent_result": false}, "new_observed": {"passed_value": false, "passed_type": "bool", "passed_truthy": false, "risk_level": null, "violation_count": 0, "llm_call_count": 0, "business_reply_returned": false, "returned_status": "not_evaluated", "business_content_in_agent_result": false}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## reranker.negative_index

Classification: **KNOWN_BUG**. The current parser accepts negative indices, duplicates or more than top_n results.
Expected current behavior: `{"doc_ids": ["doc-c"], "returned_count": 1}`
Observed: `{"doc_ids": ["doc-a", "doc-b", "doc-c"], "returned_count": 3, "fallback_used": true, "selected_indices": [0, 1, 2], "invalid_indices": [-1], "duplicate_count": 0, "candidate_count": 3, "selected_count": 3, "llm_call_count": 1}`
Desired future behavior (not asserted as current correctness): Enforce nonnegative in-range unique indices and at most top_n results.
Mismatch: ["doc_ids: expected ['doc-c'], observed ['doc-a', 'doc-b', 'doc-c']", 'returned_count: expected 1, observed 3']
Before/after: `{"kind": "unchanged", "baseline_observed": {"doc_ids": ["doc-a", "doc-b", "doc-c"], "returned_count": 3, "fallback_used": true, "selected_indices": [0, 1, 2], "invalid_indices": [-1], "duplicate_count": 0, "candidate_count": 3, "selected_count": 3, "llm_call_count": 1}, "new_observed": {"doc_ids": ["doc-a", "doc-b", "doc-c"], "returned_count": 3, "fallback_used": true, "selected_indices": [0, 1, 2], "invalid_indices": [-1], "duplicate_count": 0, "candidate_count": 3, "selected_count": 3, "llm_call_count": 1}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## reranker.duplicate_index

Classification: **KNOWN_BUG**. The current parser accepts negative indices, duplicates or more than top_n results.
Expected current behavior: `{"doc_ids": ["doc-a", "doc-a", "doc-b"], "returned_count": 3}`
Observed: `{"doc_ids": ["doc-a", "doc-b"], "returned_count": 2, "fallback_used": false, "selected_indices": [0, 1], "invalid_indices": [], "duplicate_count": 1, "candidate_count": 3, "selected_count": 2, "llm_call_count": 1}`
Desired future behavior (not asserted as current correctness): Enforce nonnegative in-range unique indices and at most top_n results.
Mismatch: ["doc_ids: expected ['doc-a', 'doc-a', 'doc-b'], observed ['doc-a', 'doc-b']", 'returned_count: expected 3, observed 2']
Before/after: `{"kind": "unchanged", "baseline_observed": {"doc_ids": ["doc-a", "doc-b"], "returned_count": 2, "fallback_used": false, "selected_indices": [0, 1], "invalid_indices": [], "duplicate_count": 1, "candidate_count": 3, "selected_count": 2, "llm_call_count": 1}, "new_observed": {"doc_ids": ["doc-a", "doc-b"], "returned_count": 2, "fallback_used": false, "selected_indices": [0, 1], "invalid_indices": [], "duplicate_count": 1, "candidate_count": 3, "selected_count": 2, "llm_call_count": 1}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## reranker.exceeds_top_n

Classification: **KNOWN_BUG**. The current parser accepts negative indices, duplicates or more than top_n results.
Expected current behavior: `{"doc_ids": ["doc-a", "doc-b", "doc-c", "doc-a"], "returned_count": 4}`
Observed: `{"doc_ids": ["doc-a", "doc-b", "doc-c"], "returned_count": 3, "fallback_used": false, "selected_indices": [0, 1, 2], "invalid_indices": [], "duplicate_count": 1, "candidate_count": 3, "selected_count": 3, "llm_call_count": 1}`
Desired future behavior (not asserted as current correctness): Enforce nonnegative in-range unique indices and at most top_n results.
Mismatch: ["doc_ids: expected ['doc-a', 'doc-b', 'doc-c', 'doc-a'], observed ['doc-a', 'doc-b', 'doc-c']", 'returned_count: expected 4, observed 3']
Before/after: `{"kind": "unchanged", "baseline_observed": {"doc_ids": ["doc-a", "doc-b", "doc-c"], "returned_count": 3, "fallback_used": false, "selected_indices": [0, 1, 2], "invalid_indices": [], "duplicate_count": 1, "candidate_count": 3, "selected_count": 3, "llm_call_count": 1}, "new_observed": {"doc_ids": ["doc-a", "doc-b", "doc-c"], "returned_count": 3, "fallback_used": false, "selected_indices": [0, 1, 2], "invalid_indices": [], "duplicate_count": 1, "candidate_count": 3, "selected_count": 3, "llm_call_count": 1}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`

## memory.checkpoint_merge

Classification: **REFERENCE_BEHAVIOR**. MemorySaver and add_messages retain user/assistant messages across the same thread; retry_count remains unused.
Expected current behavior: `{"message_counts": [2, 4], "retry_count": 0, "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"]}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [3, 3]}`
Desired future behavior (not asserted as current correctness): Keep explicit bounded multi-turn context with clear lifetime; implement retry separately.
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [4, 4]}, "new_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [3, 3]}, "baseline_mismatches": ["supervisor_sees_first_turn: expected True, observed False", "llm_call_counts: expected [4, 4], observed [3, 3]"], "after_contract_mismatches": [], "rationale": "Remove exactly the Supervisor classification call; adopt validated suggested_agent with no free override. Historical business, memory storage and component contracts remain; absent Supervisor prompt is an intentional observation change."}`

## memory.supervisor_history

Classification: **REFERENCE_BEHAVIOR**. Supervisor currently receives checkpoint message history.
Expected current behavior: `{"supervisor_sees_first_turn": true}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [3, 3]}`
Desired future behavior (not asserted as current correctness): Preserve appropriate session history within a token budget.
Mismatch: ['supervisor_sees_first_turn: expected True, observed False']
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [4, 4]}, "new_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [3, 3]}, "baseline_mismatches": ["supervisor_sees_first_turn: expected True, observed False", "llm_call_counts: expected [4, 4], observed [3, 3]"], "after_contract_mismatches": [], "rationale": "Remove exactly the Supervisor classification call; adopt validated suggested_agent with no free override. Historical business, memory storage and component contracts remain; absent Supervisor prompt is an intentional observation change."}`

## memory.ticket_latest_only

Classification: **KNOWN_RISK**. The real business process consumes messages[-1], even when Graph state contains earlier turns.
Expected current behavior: `{"business_sees_first_turn": false, "business_sees_latest_turn": true}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [3, 3]}`
Desired future behavior (not asserted as current correctness): Provide bounded relevant history and validated session entities for follow-up references; clarify missing context.
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [4, 4]}, "new_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [3, 3]}, "baseline_mismatches": ["supervisor_sees_first_turn: expected True, observed False", "llm_call_counts: expected [4, 4], observed [3, 3]"], "after_contract_mismatches": [], "rationale": "Remove exactly the Supervisor classification call; adopt validated suggested_agent with no free override. Historical business, memory storage and component contracts remain; absent Supervisor prompt is an intentional observation change."}`

## memory.rag_latest_only

Classification: **KNOWN_RISK**. The real business process consumes messages[-1], even when Graph state contains earlier turns.
Expected current behavior: `{"business_sees_first_turn": false, "business_sees_latest_turn": true}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "knowledge_rag", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "knowledge_rag", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "knowledge_rag", "llm_call_counts": [5, 5]}`
Desired future behavior (not asserted as current correctness): Provide bounded relevant history and validated session entities for follow-up references; clarify missing context.
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "knowledge_rag", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "knowledge_rag", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "knowledge_rag", "llm_call_counts": [6, 6]}, "new_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "knowledge_rag", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "knowledge_rag", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "knowledge_rag", "llm_call_counts": [5, 5]}, "baseline_mismatches": ["supervisor_sees_first_turn: expected True, observed False", "llm_call_counts: expected [6, 6], observed [5, 5]"], "after_contract_mismatches": [], "rationale": "Remove exactly the Supervisor classification call; adopt validated suggested_agent with no free override. Historical business, memory storage and component contracts remain; absent Supervisor prompt is an intentional observation change."}`

## memory.redis_not_hydrated

Classification: **KNOWN_BUG**. A prepopulated RecordingRedis is passed through the real ShortTermMemory into the real Graph factory; it is never read. This does not test a live Redis service.
Expected current behavior: `{"redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false}`
Observed: `{"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [3, 3]}`
Desired future behavior (not asserted as current correctness): Hydrate bounded Redis session context into an explicit state field without duplicating the current turn.
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [4, 4]}, "new_observed": {"message_counts": [2, 4], "second_message_types": ["human", "ai", "human", "ai"], "second_human_messages": ["fixture first-round order marker", "fixture second-round reference"], "supervisor_sees_first_turn": false, "supervisor_context_has_first_turn": true, "business_sees_first_turn": false, "business_sees_latest_turn": true, "redis_read_count": 0, "redis_marker_in_prompt": false, "redis_marker_in_state": false, "retry_count": 0, "node_order": [["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"]], "intent_status": "success", "route_target": "ticket_handler", "llm_call_counts": [3, 3]}, "baseline_mismatches": ["supervisor_sees_first_turn: expected True, observed False", "llm_call_counts: expected [4, 4], observed [3, 3]"], "after_contract_mismatches": [], "rationale": "Remove exactly the Supervisor classification call; adopt validated suggested_agent with no free override. Historical business, memory storage and component contracts remain; absent Supervisor prompt is an intentional observation change."}`

## memory.fallback_no_ttl

Classification: **KNOWN_RISK**. With Redis unavailable and ttl_seconds=0, the real in-memory fallback retains a message; no wall-clock Redis TTL claim is made.
Expected current behavior: `{"history_count": 1}`
Observed: `{"history_count": 1}`
Desired future behavior (not asserted as current correctness): Apply consistent expiry semantics to fallback state and session checkpoints.
Before/after: `{"kind": "unchanged", "baseline_observed": {"history_count": 1}, "new_observed": {"history_count": 1}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Preserve previous engineering observations, invalid gate, side effects and dependency errors."}`
