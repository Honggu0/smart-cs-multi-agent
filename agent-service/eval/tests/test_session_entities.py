"""Entity contract and actual Graph boundaries; synthetic engineering tests only."""

import json
import unittest
from unittest.mock import patch

from agents.supervisor import create_supervisor_graph
from agents.ticket_handler import TicketStore
from eval.adapters.common import initial_state
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.intent_graph import intent_output
from eval.fixtures.memory_backends import StaticRetriever
from eval.metrics.behavior_diff import compare_behavior
from eval.run import ROOT, characterize, load_cases, load_change_contract
from memory.entities import (
    SessionEntities,
    active_session_entities,
    load_session_entities,
    update_session_entities,
)
from memory.working_memory import WorkingMemory

FIXTURE = ROOT / "eval/fixtures/session_entity_cases.jsonl"
CASES = load_cases(FIXTURE)
CONTRACT, BASELINE = load_change_contract(
    ROOT
    / "eval/contracts/ticket-persistence-ticket-mcp-embedding-provider-entities-regression-v1.json",
    CASES,
    FIXTURE,
)


def decision(entities):
    result = json.loads(intent_output())
    result["entities"] = entities
    return {"status": "success", "result": result, "validation_errors": []}


class EntityContractTests(unittest.TestCase):
    def test_entities_whitelist_strict_values_and_no_business_facts(self):
        memory = WorkingMemory()
        memory.update("s", {"session_entities": {"active_order_id": "ORD123"}})
        for key in ["order_id", "ticket_id", "current_topic"]:
            for value in [True, 1, 1.2, "", " ", "x" * 129, "bad\nvalue", "bad\u200bvalue"]:
                with self.subTest(case_id=f"entities.validation.{key}.{value!r}"):
                    before = memory.get_context("s")
                    result, fields = update_session_entities(memory, "s", decision({key: value}))
                    self.assertEqual(result, {"active_order_id": "ORD123"})
                    self.assertEqual(fields, [])
                    self.assertEqual(memory.get_context("s"), before)
        result, _ = update_session_entities(
            memory,
            "s",
            decision({"permission": True, "order_status": "refunded", "ownership": "owner"}),
        )
        self.assertEqual(result, {"active_order_id": "ORD123"})
        with self.assertRaises(ValueError):
            SessionEntities.model_validate({"permission": True})

    def test_entities_invalid_full_decision_cannot_mutate_memory(self):
        memory = WorkingMemory()
        memory.update("s", {"session_entities": {"active_order_id": "OLD"}})
        bad = [None, {}, {"status": "invalid_decision"}, decision({"order_id": None})]
        invalid_confidence = decision({"order_id": "NEW"})
        invalid_confidence["result"]["confidence"] = "0.9"
        bad.append(invalid_confidence)
        for index, value in enumerate(bad):
            with self.subTest(case_id=f"entities.invalid_decision.{index}"):
                before = memory.export_for_persistence("s")
                entities, fields = update_session_entities(memory, "s", value)
                self.assertEqual(entities, {"active_order_id": "OLD"})
                self.assertEqual(fields, [])
                self.assertEqual(memory.get_context("s"), before["context"])
                self.assertEqual(memory.get_history("s"), before["history"])

    def test_entities_missing_session_never_uses_default_session(self):
        memory = WorkingMemory()
        for session in [None, "", " ", 5]:
            with self.subTest(case_id=f"entities.session.{session!r}"):
                self.assertEqual(
                    update_session_entities(memory, session, decision({"order_id": "NEW"})),
                    ({}, []),
                )
        self.assertEqual(dict(memory._context), {})

    def test_entities_render_session_binding_and_value_only_contract(self):
        state = {
            "session_id": "b",
            "session_entities_session_id": "a",
            "session_entities": {"active_order_id": "FOREIGN"},
        }
        self.assertEqual(active_session_entities(state), "")
        state["session_entities_session_id"] = "b"
        self.assertIn("FOREIGN", active_session_entities(state))
        state["session_entities"] = {"permission": True}
        self.assertEqual(active_session_entities(state), "")

    def test_entities_clear_and_process_restart_drop_references(self):
        memory = WorkingMemory()
        update_session_entities(memory, "s", decision({"order_id": "ORD123"}))
        self.assertEqual(load_session_entities(WorkingMemory(), "s"), {})
        memory.clear("s")
        self.assertEqual(load_session_entities(memory, "s"), {})

    def test_entities_unchanged_value_does_not_append_update(self):
        memory = WorkingMemory()
        expected = {"active_order_id": "ORD123"}
        update_session_entities(memory, "s", decision({"order_id": "ORD123"}))
        history = memory.get_history("s")
        self.assertEqual(
            update_session_entities(memory, "s", decision({"order_id": "ORD123"})), (expected, [])
        )
        self.assertEqual(memory.get_history("s"), history)


class EntityGraphTests(unittest.IsolatedAsyncioTestCase):
    async def test_entities_checkpoint_foreign_state_is_replaced_not_consumed(self):
        llm = FakeLLM(
            [
                intent_output(),
                '{"action":"query","ticket_id":"T123"}',
                '{"passed":true,"risk_level":"low","violations":[]}',
            ]
        )
        with patch("agents.ticket_handler.TicketStore", return_value=TicketStore()):
            graph = create_supervisor_graph(llm=llm, long_term_memory=StaticRetriever())
            config = {"configurable": {"thread_id": "same-checkpoint"}}
            state = initial_state("old")
            state.update(
                session_id="a",
                session_entities={"active_order_id": "FOREIGN"},
                session_entities_session_id="a",
            )
            graph.update_state(config, state)
            current = initial_state("那这个呢？")
            current["session_id"] = "b"
            result = await graph.ainvoke(current, config)
        llm.assert_consumed()
        self.assertEqual(result["session_entities"], {})
        self.assertEqual(result["session_entities_session_id"], "b")
        self.assertNotIn("FOREIGN", json.dumps(llm.calls))


def test_for(case):
    async def test(self):
        result = await characterize(case)
        self.assertIsNone(result.harness_error, result.model_dump())
        diff = compare_behavior(result, BASELINE[case.case_id], CONTRACT.expectations[case.case_id])
        self.assertNotEqual(diff["kind"], "unexpected_regression", diff)
        for turn in result.observation.observed["turns"]:
            self.assertEqual(turn["entity_update_llm_calls"], 0)
            self.assertEqual(turn["side_effect_count"], 0)
            self.assertFalse(turn["cross_session_leak"])
            self.assertFalse(turn["ownership_bypass"])
        for inputs, raw in zip(case.inputs["turns"], result.observation.raw["turns"]):
            self.assertEqual(raw["updater_llm_deltas"], [] if inputs.get("invalid_intent") else [0])
            if inputs.get("user", "owner") != "owner":
                payload = json.dumps(raw["ticket_results"])
                self.assertNotIn("OWNER_ONLY_SUMMARY", payload)
                self.assertNotIn("OWNER_ONLY_DETAILS", payload)

    test.__doc__ = case.case_id
    return test


for fixture_case in CASES:
    setattr(
        EntityGraphTests, "test_" + fixture_case.case_id.replace(".", "_"), test_for(fixture_case)
    )
