# Engineering behavior evaluation

Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.
Matching the current oracle does NOT mean the behavior is correct or safe.
Case classifications describe historical baseline risks; see the explicit behavior comparison.
No model-quality metrics were measured.
Raw ticket/message IDs, timestamps and timings may vary; observations are stable.
Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.

Counts: {"KNOWN_BUG": 0, "KNOWN_RISK": 3, "REFERENCE_BEHAVIOR": 12, "behavior_drift": 0, "cases": 15, "current_behavior_matches": 15, "harness_errors": 0, "recorded_agent_errors": 0}

| case_id | Historical classification | Frozen behavior match | Change outcome |
|---|---|---|---|
| hydration.redis_marker | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.current_turn_dedup | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.ticket_followup | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.rag_followup | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.intent_context | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.cross_session | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.same_user_other_session | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.no_history | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.fallback | KNOWN_RISK | MATCH | not compared |
| hydration.same_text | KNOWN_RISK | MATCH | not compared |
| hydration.checkpoint_duplicate | KNOWN_RISK | MATCH | not compared |
| hydration.bounded | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.zero_budget | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.no_receipt_same_text | REFERENCE_BEHAVIOR | MATCH | not compared |
| hydration.stale_context | REFERENCE_BEHAVIOR | MATCH | not compared |

## hydration.redis_marker

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.current_turn_dedup

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.ticket_followup

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.rag_followup

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "knowledge_rag", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 5}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "knowledge_rag", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 5}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.intent_context

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.cross_session

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.same_user_other_session

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.no_history

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.fallback

Classification: **KNOWN_RISK**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.same_text

Classification: **KNOWN_RISK**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": true, "intent_prompt_history_visible": true, "history_marker_occurrences": 1, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": true, "intent_prompt_history_visible": true, "history_marker_occurrences": 1, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.checkpoint_duplicate

Classification: **KNOWN_RISK**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.bounded

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.zero_budget

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.no_receipt_same_text

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": true, "intent_prompt_history_visible": true, "history_marker_occurrences": 1, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": true, "intent_prompt_history_visible": true, "history_marker_occurrences": 1, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.

## hydration.stale_context

Classification: **REFERENCE_BEHAVIOR**. Synthetic memory integration boundaries; before observations measured on unchanged Phase 8 production; no real Redis reliability or model-quality claims.
Expected current behavior: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Observed: `{"redis_read_count": 0, "hydrated_message_count": 0, "context_source": null, "current_turn_occurrences": 1, "cross_session_leak": false, "business_prompt_history_visible": false, "intent_prompt_history_visible": false, "history_marker_occurrences": 0, "context_truncated": null, "current_turn_trimmed": null, "recent_contents": [], "node_order": ["intent_router", "intent_gate", "supervisor", "ticket_handler", "compliance_check", "synthesize"], "side_effect_count": 0, "llm_call_count": 3}`
Desired future behavior (not asserted as current correctness): Hydrate only bounded current-session evidence, trim the exact current receipt, never merge checkpoint history into business prompts.
