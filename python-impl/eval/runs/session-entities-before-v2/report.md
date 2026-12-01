# Engineering behavior evaluation

Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.
Matching the current oracle does NOT mean the behavior is correct or safe.
Case classifications describe historical baseline risks; see the explicit behavior comparison.
No model-quality metrics were measured.
Raw ticket/message IDs, timestamps and timings may vary; observations are stable.
Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.

Counts: {"KNOWN_BUG": 7, "KNOWN_RISK": 0, "REFERENCE_BEHAVIOR": 8, "behavior_drift": 0, "cases": 15, "current_behavior_matches": 15, "harness_errors": 0, "recorded_agent_errors": 0}

| case_id | Historical classification | Frozen behavior match | Change outcome |
|---|---|---|---|
| entities.first_extraction | KNOWN_BUG | MATCH | not compared |
| entities.follow_up | KNOWN_BUG | MATCH | not compared |
| entities.entity_switch | KNOWN_BUG | MATCH | not compared |
| entities.ticket_entity | KNOWN_BUG | MATCH | not compared |
| entities.no_clear | REFERENCE_BEHAVIOR | MATCH | not compared |
| entities.invalid_intent | REFERENCE_BEHAVIOR | MATCH | not compared |
| entities.cross_session | REFERENCE_BEHAVIOR | MATCH | not compared |
| entities.ownership | REFERENCE_BEHAVIOR | MATCH | not compared |
| entities.current_explicit_wins | KNOWN_BUG | MATCH | not compared |
| entities.no_entity_guess | REFERENCE_BEHAVIOR | MATCH | not compared |
| entities.invalid_values | REFERENCE_BEHAVIOR | MATCH | not compared |
| entities.unknown_business_facts | REFERENCE_BEHAVIOR | MATCH | not compared |
| entities.topic_rag | KNOWN_BUG | MATCH | not compared |
| entities.same_user_different_session | REFERENCE_BEHAVIOR | MATCH | not compared |
| entities.partial_invalid | KNOWN_BUG | MATCH | not compared |

## entities.first_extraction

Classification: **KNOWN_BUG**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {}, "intent_entities": {"order_id": "ORD123"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {}, "intent_entities": {"order_id": "ORD123"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.follow_up

Classification: **KNOWN_BUG**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {}, "intent_entities": {"order_id": "ORD123"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}, {"before_entities": {}, "intent_entities": {}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {}, "intent_entities": {"order_id": "ORD123"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}, {"before_entities": {}, "intent_entities": {}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.entity_switch

Classification: **KNOWN_BUG**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {"order_id": "ORD456"}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {"order_id": "ORD456"}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.ticket_entity

Classification: **KNOWN_BUG**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {}, "intent_entities": {"ticket_id": "T123"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {}, "intent_entities": {"ticket_id": "T123"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.no_clear

Classification: **REFERENCE_BEHAVIOR**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.invalid_intent

Classification: **REFERENCE_BEHAVIOR**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": null, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": false, "returned_status": null, "entity_update_llm_calls": 0, "llm_call_count": 1, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": null, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": false, "returned_status": null, "entity_update_llm_calls": 0, "llm_call_count": 1, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.cross_session

Classification: **REFERENCE_BEHAVIOR**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {}, "intent_entities": {}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {}, "intent_entities": {}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.ownership

Classification: **REFERENCE_BEHAVIOR**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {"active_ticket_id": "T123"}, "intent_entities": {}, "after_entities": {"active_ticket_id": "T123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": false, "returned_status": "forbidden", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {"active_ticket_id": "T123"}, "intent_entities": {}, "after_entities": {"active_ticket_id": "T123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": false, "returned_status": "forbidden", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.current_explicit_wins

Classification: **KNOWN_BUG**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {"order_id": "ORD999"}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {"order_id": "ORD999"}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.no_entity_guess

Classification: **REFERENCE_BEHAVIOR**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {}, "intent_entities": {}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {}, "intent_entities": {}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.invalid_values

Classification: **REFERENCE_BEHAVIOR**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {"order_id": true, "ticket_id": "bad id", "current_topic": " "}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {"order_id": true, "ticket_id": "bad id", "current_topic": " "}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.unknown_business_facts

Classification: **REFERENCE_BEHAVIOR**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {}, "intent_entities": {"permission": true, "order_status": "refunded", "order": "ORD123"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {}, "intent_entities": {"permission": true, "order_status": "refunded", "order": "ORD123"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.topic_rag

Classification: **KNOWN_BUG**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {}, "intent_entities": {"current_topic": "refund"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": false, "returned_status": null, "entity_update_llm_calls": 0, "llm_call_count": 5, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {}, "intent_entities": {"current_topic": "refund"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": false, "returned_status": null, "entity_update_llm_calls": 0, "llm_call_count": 5, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.same_user_different_session

Classification: **REFERENCE_BEHAVIOR**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {}, "intent_entities": {"order_id": "FOREIGN_ENTITY"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}, {"before_entities": {}, "intent_entities": {}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {}, "intent_entities": {"order_id": "FOREIGN_ENTITY"}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}, {"before_entities": {}, "intent_entities": {}, "after_entities": {}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.

## entities.partial_invalid

Classification: **KNOWN_BUG**. Scripted Intent outputs exercise deterministic persistence and prompt boundaries, not extraction quality. Prior implementation ignores entity references.
Expected current behavior: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {"order_id": " ", "ticket_id": "T123"}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Observed: `{"turns": [{"before_entities": {"active_order_id": "ORD123"}, "intent_entities": {"order_id": " ", "ticket_id": "T123"}, "after_entities": {"active_order_id": "ORD123"}, "updated_fields": [], "business_prompt_entities_visible": false, "business_entity_context": [], "cross_session_leak": false, "ownership_bypass": false, "owner_content_visible": true, "returned_status": "success", "entity_update_llm_calls": 0, "llm_call_count": 3, "side_effect_count": 0}]}`
Desired future behavior (not asserted as current correctness): Maintain only valid conversation references per session; expose bounded structured context without granting authorization or extra LLM calls.
