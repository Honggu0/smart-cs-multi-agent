# Engineering behavior evaluation

Synthetic fault fixtures + real production Agent/Graph code + FakeLLM.
Matching the current oracle does NOT mean the behavior is correct or safe.
Case classifications describe historical baseline risks; see the explicit behavior comparison.
No model-quality metrics were measured.
Raw ticket/message IDs, timestamps and timings may vary; observations are stable.
Real Redis, retrieval quality, external MCP, API transport and Jaeger are not evaluated.

Counts: {"KNOWN_BUG": 33, "KNOWN_RISK": 0, "REFERENCE_BEHAVIOR": 8, "behavior_drift": 33, "cases": 41, "current_behavior_matches": 8, "harness_errors": 0, "intentional_behavior_change": 33, "recorded_agent_errors": 1, "unchanged": 8, "unexpected_regression": 0}

| case_id | Historical classification | Frozen behavior match | Change outcome |
|---|---|---|---|
| intent.valid_consultation | REFERENCE_BEHAVIOR | MATCH | unchanged |
| intent.valid_transaction | REFERENCE_BEHAVIOR | MATCH | unchanged |
| intent.valid_compliance | REFERENCE_BEHAVIOR | MATCH | unchanged |
| intent.valid_zero | REFERENCE_BEHAVIOR | MATCH | unchanged |
| intent.valid_one | REFERENCE_BEHAVIOR | MATCH | unchanged |
| intent.valid_entities | REFERENCE_BEHAVIOR | MATCH | unchanged |
| intent.valid_unknown | REFERENCE_BEHAVIOR | MATCH | unchanged |
| intent.non_json | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.empty_string | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.array | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.null | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.missing_primary_intent | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.missing_secondary_intent | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.missing_confidence | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.missing_entities | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.missing_suggested_agent | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.illegal_primary | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.null_primary | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.numeric_primary | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.blank_secondary | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.null_secondary | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.list_secondary | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.numeric_secondary | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.confidence_high | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.confidence_negative | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.confidence_string | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.confidence_null | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.confidence_int_zero | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.confidence_int_one | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.confidence_bool | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.confidence_nan | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.agent_refund_agent | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.agent_planner | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.agent_unknown_agent | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.entities_list | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.entities_string | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.entities_null | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.entities_nested | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.extra_field | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.duplicate_key | KNOWN_BUG | DRIFT/ERROR | intentional_behavior_change |
| intent.llm_exception | REFERENCE_BEHAVIOR | MATCH | unchanged |

## intent.valid_consultation

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Before/after: `{"kind": "unchanged", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.valid_transaction

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "transaction", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "ticket_handler", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "transaction", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "ticket_handler", "llm_call_count": 1, "error_type": null, "returned_status": "success"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Before/after: `{"kind": "unchanged", "baseline_observed": {"primary_intent": "transaction", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "ticket_handler", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": "transaction", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "ticket_handler", "llm_call_count": 1, "error_type": null, "returned_status": "success"}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.valid_compliance

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "compliance", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "compliance_checker", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "compliance", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "compliance_checker", "llm_call_count": 1, "error_type": null, "returned_status": "success"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Before/after: `{"kind": "unchanged", "baseline_observed": {"primary_intent": "compliance", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "compliance_checker", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": "compliance", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "compliance_checker", "llm_call_count": 1, "error_type": null, "returned_status": "success"}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.valid_zero

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Before/after: `{"kind": "unchanged", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.valid_one

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Before/after: `{"kind": "unchanged", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.valid_entities

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": "fixture-order", "amount": 1.5, "quantity": 2, "verified": false}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": "fixture-order", "amount": 1.5, "quantity": 2, "verified": false}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Before/after: `{"kind": "unchanged", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": "fixture-order", "amount": 1.5, "quantity": 2, "verified": false}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": "fixture-order", "amount": 1.5, "quantity": 2, "verified": false}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.valid_unknown

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Before/after: `{"kind": "unchanged", "baseline_observed": {"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null, "returned_status": "success"}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.non_json

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.0, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'unknown', observed None", "secondary_intent: expected 'unknown', observed None", 'confidence: expected 0.0, observed None', 'entities: expected {}, observed None', "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.0, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'unknown', observed None", "secondary_intent: expected 'unknown', observed None", "confidence: expected 0.0, observed None", "entities: expected {}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.empty_string

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.0, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'unknown', observed None", "secondary_intent: expected 'unknown', observed None", 'confidence: expected 0.0, observed None', 'entities: expected {}, observed None', "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "unknown", "secondary_intent": "unknown", "confidence": 0.0, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'unknown', observed None", "secondary_intent: expected 'unknown', observed None", "confidence: expected 0.0, observed None", "entities: expected {}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.array

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "AttributeError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["error_type: expected 'AttributeError', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "AttributeError"}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["error_type: expected 'AttributeError', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.null

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "AttributeError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["error_type: expected 'AttributeError', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "AttributeError"}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["error_type: expected 'AttributeError', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.missing_primary_intent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "unknown", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'unknown', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "unknown", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'unknown', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.missing_secondary_intent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'unknown', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "unknown", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'unknown', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.missing_confidence

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.0, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.0, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.missing_entities

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', 'entities: expected {}, observed None', "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected {}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.missing_suggested_agent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.illegal_primary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["error_type: expected 'ValueError', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["error_type: expected 'ValueError', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.null_primary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["error_type: expected 'ValueError', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["error_type: expected 'ValueError', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.numeric_primary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["error_type: expected 'ValueError', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "ValueError"}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["error_type: expected 'ValueError', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.blank_secondary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "  ", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected '  ', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "  ", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected '  ', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.null_secondary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": null, "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": null, "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.list_secondary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": [], "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", 'secondary_intent: expected [], observed None', 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": [], "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected [], observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.numeric_secondary

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": 1, "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", 'secondary_intent: expected 1, observed None', 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": 1, "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 1, observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.confidence_high

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 2, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 2, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 2, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 2, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.confidence_negative

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": -0.1, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected -0.1, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": -0.1, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected -0.1, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.confidence_string

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": "0.8", "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected '0.8', observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": "0.8", "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected '0.8', observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.confidence_null

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": null, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": null, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.confidence_int_zero

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.confidence_int_one

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 1, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 1, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 1, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.confidence_bool

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": true, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected True, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": true, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected True, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.confidence_nan

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": NaN, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected nan, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": NaN, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected nan, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.agent_refund_agent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "refund_agent", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'refund_agent', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "refund_agent", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'refund_agent', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.agent_planner

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "planner", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'planner', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "planner", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'planner', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.agent_unknown_agent

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "unknown_agent", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'unknown_agent', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "unknown_agent", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'unknown_agent', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.entities_list

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": [], "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', 'entities: expected [], observed None', "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": [], "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected [], observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.entities_string

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": "fixture", "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "entities: expected 'fixture', observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": "fixture", "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected 'fixture', observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.entities_null

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": null, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": null, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.entities_nested

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": {"id": "fixture"}}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'order': {'id': 'fixture'}}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"order": {"id": "fixture"}}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected {'order': {'id': 'fixture'}}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.extra_field

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.9, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.9, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.9, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.duplicate_key

Classification: **KNOWN_BUG**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.5, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Mismatch: ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", 'confidence: expected 0.5, observed None', "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"]
Before/after: `{"kind": "intentional_behavior_change", "baseline_observed": {"primary_intent": "consultation", "secondary_intent": "product_inquiry", "confidence": 0.5, "entities": {"product": "fixture product"}, "suggested_agent": "knowledge_rag", "llm_call_count": 1, "error_type": null}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": null, "returned_status": "invalid_decision"}, "baseline_mismatches": ["primary_intent: expected 'consultation', observed None", "secondary_intent: expected 'product_inquiry', observed None", "confidence: expected 0.5, observed None", "entities: expected {'product': 'fixture product'}, observed None", "suggested_agent: expected 'knowledge_rag', observed None"], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`

## intent.llm_exception

Classification: **REFERENCE_BEHAVIOR**. First component characterization measured before production modification; synthetic output is not an intent quality label.
Expected current behavior: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "RuntimeError"}`
Observed: `{"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "RuntimeError"}`
Desired future behavior (not asserted as current correctness): Only a strict validated decision may expose a whitelisted route; dependency errors propagate.
Recorded agent errors: [{'type': 'RuntimeError', 'phase': 'agent', 'message': 'Synthetic component error; exception text withheld'}]
Before/after: `{"kind": "unchanged", "baseline_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "RuntimeError"}, "new_observed": {"primary_intent": null, "secondary_intent": null, "confidence": null, "entities": null, "suggested_agent": null, "llm_call_count": 1, "error_type": "RuntimeError"}, "baseline_mismatches": [], "after_contract_mismatches": [], "rationale": "Strict invalid decision exposes no route; valid fields and propagated dependency error remain unchanged. Before was measured in this stage, not historical baseline-v1."}`
