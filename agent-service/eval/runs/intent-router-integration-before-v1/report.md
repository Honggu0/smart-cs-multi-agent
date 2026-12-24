# Engineering behavior evaluation

Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.
Matching the current oracle does NOT mean the behavior is correct or safe.
Case classifications describe historical baseline risks; see the explicit behavior comparison.
No model-quality metrics were measured.
Raw ticket/message IDs, timestamps and timings may vary; observations are stable.
Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.

Counts: {"KNOWN_BUG": 0, "KNOWN_RISK": 2, "REFERENCE_BEHAVIOR": 7, "behavior_drift": 0, "cases": 9, "current_behavior_matches": 9, "harness_errors": 0, "recorded_agent_errors": 0}

| case_id | Historical classification | Frozen behavior match | Change outcome |
|---|---|---|---|
| integration.valid_knowledge | REFERENCE_BEHAVIOR | MATCH | not compared |
| integration.valid_ticket | REFERENCE_BEHAVIOR | MATCH | not compared |
| integration.valid_compliance | REFERENCE_BEHAVIOR | MATCH | not compared |
| integration.invalid_intent | KNOWN_RISK | MATCH | not compared |
| integration.stale_previous_route | KNOWN_RISK | MATCH | not compared |
| integration.invalid_supervisor | REFERENCE_BEHAVIOR | MATCH | not compared |
| integration.zero_confidence | REFERENCE_BEHAVIOR | MATCH | not compared |
| integration.one_confidence | REFERENCE_BEHAVIOR | MATCH | not compared |
| integration.supervisor_override | REFERENCE_BEHAVIOR | MATCH | not compared |

## integration.valid_knowledge

Classification: **REFERENCE_BEHAVIOR**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "knowledge_rag", "node_order": ["supervisor", "knowledge_rag", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 5, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": true, "message_count": 2}], "side_effect_count": 0}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "knowledge_rag", "node_order": ["supervisor", "knowledge_rag", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 5, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": true, "message_count": 2}], "side_effect_count": 0}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.

## integration.valid_ticket

Classification: **REFERENCE_BEHAVIOR**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 2}], "side_effect_count": 0}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 2}], "side_effect_count": 0}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.

## integration.valid_compliance

Classification: **REFERENCE_BEHAVIOR**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "compliance_checker", "node_order": ["supervisor", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 1, "compliance_passed": false, "compliance_status": "not_evaluated", "business_reply_returned": false, "message_count": 2}], "side_effect_count": 0}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "compliance_checker", "node_order": ["supervisor", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 1, "compliance_passed": false, "compliance_status": "not_evaluated", "business_reply_returned": false, "message_count": 2}], "side_effect_count": 0}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.

## integration.invalid_intent

Classification: **KNOWN_RISK**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 1, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 2}], "side_effect_count": 1}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 1, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 2}], "side_effect_count": 1}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.

## integration.stale_previous_route

Classification: **KNOWN_RISK**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 1, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 2}, {"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 1, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 4}], "side_effect_count": 2}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 1, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 2}, {"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 1, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 4}], "side_effect_count": 2}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.

## integration.invalid_supervisor

Classification: **REFERENCE_BEHAVIOR**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "knowledge_rag", "node_order": ["supervisor", "knowledge_rag", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 5, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": true, "message_count": 2}], "side_effect_count": 0}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "knowledge_rag", "node_order": ["supervisor", "knowledge_rag", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 5, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": true, "message_count": 2}], "side_effect_count": 0}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.

## integration.zero_confidence

Classification: **REFERENCE_BEHAVIOR**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "knowledge_rag", "node_order": ["supervisor", "knowledge_rag", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 5, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": true, "message_count": 2}], "side_effect_count": 0}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "knowledge_rag", "node_order": ["supervisor", "knowledge_rag", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 5, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": true, "message_count": 2}], "side_effect_count": 0}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.

## integration.one_confidence

Classification: **REFERENCE_BEHAVIOR**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 2}], "side_effect_count": 0}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "ticket_handler", "node_order": ["supervisor", "ticket_handler", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 3, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": false, "message_count": 2}], "side_effect_count": 0}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.

## integration.supervisor_override

Classification: **REFERENCE_BEHAVIOR**. First measured Graph integration before; synthetic model scripts are not routing-quality labels.
Expected current behavior: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "knowledge_rag", "node_order": ["supervisor", "knowledge_rag", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 5, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": true, "message_count": 2}], "side_effect_count": 0}`
Observed: `{"turns": [{"intent_status": null, "structured_intent": null, "suggested_agent": null, "supervisor_route": null, "supervisor_fallback_used": false, "route_target": "knowledge_rag", "node_order": ["supervisor", "knowledge_rag", "compliance_check", "synthesize"], "clarification_used": false, "side_effect_count": 0, "llm_call_count": 5, "compliance_passed": true, "compliance_status": "success", "business_reply_returned": true, "message_count": 2}], "side_effect_count": 0}`
Desired future behavior (not asserted as current correctness): Current validated intent gates business execution; invalid intent clarifies without side effects; stale route is cleared.
