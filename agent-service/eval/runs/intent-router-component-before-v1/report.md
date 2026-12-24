# Engineering behavior evaluation

Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.
Matching the current oracle does NOT mean the behavior is correct or safe.
Case classifications describe historical baseline risks; see the explicit behavior comparison.
No model-quality metrics were measured.
Raw ticket/message IDs, timestamps and timings may vary; observations are stable.
Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.

Counts: {"KNOWN_BUG": 33, "KNOWN_RISK": 0, "REFERENCE_BEHAVIOR": 8, "behavior_drift": 0, "cases": 41, "current_behavior_matches": 41, "harness_errors": 0, "recorded_agent_errors": 6}

| case_id | Historical classification | Frozen behavior match | Change outcome |
|---|---|---|---|
| intent.valid_consultation | REFERENCE_BEHAVIOR | MATCH | not compared |
| intent.valid_transaction | REFERENCE_BEHAVIOR | MATCH | not compared |
| intent.valid_compliance | REFERENCE_BEHAVIOR | MATCH | not compared |
| intent.valid_zero | REFERENCE_BEHAVIOR | MATCH | not compared |
| intent.valid_one | REFERENCE_BEHAVIOR | MATCH | not compared |
| intent.valid_entities | REFERENCE_BEHAVIOR | MATCH | not compared |
| intent.valid_unknown | REFERENCE_BEHAVIOR | MATCH | not compared |
| intent.non_json | KNOWN_BUG | MATCH | not compared |
| intent.empty_string | KNOWN_BUG | MATCH | not compared |
| intent.array | KNOWN_BUG | MATCH | not compared |
| intent.null | KNOWN_BUG | MATCH | not compared |
| intent.missing_primary_intent | KNOWN_BUG | MATCH | not compared |
| intent.missing_secondary_intent | KNOWN_BUG | MATCH | not compared |
| intent.missing_confidence | KNOWN_BUG | MATCH | not compared |
| intent.missing_entities | KNOWN_BUG | MATCH | not compared |
| intent.missing_suggested_agent | KNOWN_BUG | MATCH | not compared |
| intent.illegal_primary | KNOWN_BUG | MATCH | not compared |
| intent.null_primary | KNOWN_BUG | MATCH | not compared |
| intent.numeric_primary | KNOWN_BUG | MATCH | not compared |
| intent.blank_secondary | KNOWN_BUG | MATCH | not compared |
| intent.null_secondary | KNOWN_BUG | MATCH | not compared |
| intent.list_secondary | KNOWN_BUG | MATCH | not compared |
| intent.numeric_secondary | KNOWN_BUG | MATCH | not compared |
| intent.confidence_high | KNOWN_BUG | MATCH | not compared |
| intent.confidence_negative | KNOWN_BUG | MATCH | not compared |
| intent.confidence_string | KNOWN_BUG | MATCH | not compared |
| intent.confidence_null | KNOWN_BUG | MATCH | not compared |
| intent.confidence_int_zero | KNOWN_BUG | MATCH | not compared |
| intent.confidence_int_one | KNOWN_BUG | MATCH | not compared |
| intent.confidence_bool | KNOWN_BUG | MATCH | not compared |
| intent.confidence_nan | KNOWN_BUG | MATCH | not compared |
| intent.agent_refund_agent | KNOWN_BUG | MATCH | not compared |
| intent.agent_planner | KNOWN_BUG | MATCH | not compared |
| intent.agent_unknown_agent | KNOWN_BUG | MATCH | not compared |
| intent.entities_list | KNOWN_BUG | MATCH | not compared |
| intent.entities_string | KNOWN_BUG | MATCH | not compared |
| intent.entities_null | KNOWN_BUG | MATCH | not compared |
| intent.entities_nested | KNOWN_BUG | MATCH | not compared |
| intent.extra_field | KNOWN_BUG | MATCH | not compared |
| intent.duplicate_key | KNOWN_BUG | MATCH | not compared |
| intent.llm_exception | REFERENCE_BEHAVIOR | MATCH | not compared |

## intent.valid_consultation

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.valid_transaction

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "transaction", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "ticket_handler", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "transaction", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "ticket_handler", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.valid_compliance

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "compliance", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "compliance_checker", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "compliance", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "compliance_checker", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.valid_zero

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.valid_one

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.valid_entities

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": "fixture-order", "amount": 1.5, "quantity": 2, "verified": false}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": "fixture-order", "amount": 1.5, "quantity": 2, "verified": false}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.valid_unknown

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.non_json

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.0, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.0, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.empty_string

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.0, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.0, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.array

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "AttributeError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "AttributeError"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Recorded agent errors: [{'type': 'AttributeError', 'phase': 'agent', 'message': 'Synthetic component error; exception text withheld'}]

## intent.null

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "AttributeError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "AttributeError"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Recorded agent errors: [{'type': 'AttributeError', 'phase': 'agent', 'message': 'Synthetic component error; exception text withheld'}]

## intent.missing_primary_intent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "unknown", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "unknown", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.missing_secondary_intent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.missing_confidence

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.missing_entities

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.missing_suggested_agent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.illegal_primary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Recorded agent errors: [{'type': 'ValueError', 'phase': 'agent', 'message': 'Synthetic component error; exception text withheld'}]

## intent.null_primary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Recorded agent errors: [{'type': 'ValueError', 'phase': 'agent', 'message': 'Synthetic component error; exception text withheld'}]

## intent.numeric_primary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Recorded agent errors: [{'type': 'ValueError', 'phase': 'agent', 'message': 'Synthetic component error; exception text withheld'}]

## intent.blank_secondary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "  ", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "  ", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.null_secondary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": null, "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": null, "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.list_secondary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": [], "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": [], "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.numeric_secondary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": 1, "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": 1, "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.confidence_high

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 2, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 2, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.confidence_negative

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": -0.1, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": -0.1, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.confidence_string

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": "0.8", "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": "0.8", "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.confidence_null

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": null, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": null, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.confidence_int_zero

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.confidence_int_one

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.confidence_bool

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": true, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": true, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.confidence_nan

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": NaN, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": NaN, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.agent_refund_agent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "refund_agent", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "refund_agent", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.agent_planner

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "planner", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "planner", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.agent_unknown_agent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "unknown_agent", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "unknown_agent", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.entities_list

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": [], "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": [], "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.entities_string

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": "fixture", "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": "fixture", "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.entities_null

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": null, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": null, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.entities_nested

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": {"id": "fixture"}}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": {"id": "fixture"}}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.extra_field

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.duplicate_key

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.5, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.5, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.

## intent.llm_exception

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "RuntimeError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "RuntimeError"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Recorded agent errors: [{'type': 'RuntimeError', 'phase': 'agent', 'message': 'Synthetic component error; exception text withheld'}]
