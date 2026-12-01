"""Reranker output-boundary tests; synthetic rankings are not retrieval quality labels."""

import asyncio
import itertools
import unittest

from agents.knowledge_rag import KnowledgeRAGAgent, validate_reranker_selection
from eval.adapters.common import initial_state
from eval.fixtures.fake_llm import FakeLLM
from eval.fixtures.memory_backends import StaticRetriever
from eval.safety import offline_execution

CASES = [
    ("reranker.validation.negative", "-1", [0, 1, 2], True, [-1], 0),
    ("reranker.validation.mixed_negative", "-1,0", [0], False, [-1], 0),
    ("reranker.validation.duplicate", "0,0,1", [0, 1], False, [], 1),
    ("reranker.validation.exceeds_top_n", "0,1,2,0", [0, 1, 2], False, [], 1),
    ("reranker.validation.out_of_range", "99", [0, 1, 2], True, [99], 0),
    ("reranker.validation.mixed_out_of_range", "0,99,1", [0, 1], False, [99], 0),
    ("reranker.validation.non_integer", "abc", [0, 1, 2], True, [], 0),
    ("reranker.validation.mixed_non_integer", "0,abc,2", [0, 2], False, [], 0),
    ("reranker.validation.empty", "", [0, 1, 2], True, [], 0),
    ("reranker.validation.whitespace", " \n\t ", [0, 1, 2], True, [], 0),
    ("reranker.validation.valid_whitespace", " 2 ,\n 0 , 1 ", [2, 0, 1], False, [], 0),
    ("reranker.validation.malformed_json", "[0,1,2]", [1], False, [], 0),
    ("reranker.validation.malformed_separator", "0;1;2", [0, 1, 2], True, [], 0),
    ("reranker.validation.empty_tokens", "0,,2,", [0, 2], False, [], 0),
    ("reranker.validation.fractional_token", "1.0,2", [2], False, [], 0),
]


class CheckedDocuments(list):
    def __init__(self, count=3):
        super().__init__({"id": f"doc-{i}", "content": f"fixture {i}"} for i in range(count))
        self.accesses = []

    def __getitem__(self, index):
        # Observe actual execution, not only validator metadata.
        if type(index) is not int or not 0 <= index < len(self):
            raise AssertionError(f"Unsafe document index: {index!r}")
        self.accesses.append(index)
        return super().__getitem__(index)


class RerankerTests(unittest.IsolatedAsyncioTestCase):
    async def test_reranker_validation_truncates_distinct_candidates_and_preserves_order(self):
        documents = CheckedDocuments(5)
        llm = FakeLLM(["4,2,4,0,3,1"])
        selections = []
        with offline_execution():
            result = await KnowledgeRAGAgent(llm, StaticRetriever()).rerank_documents(
                "fixture", documents, top_k=3, selection_observer=selections.append
            )
        self.assertEqual([doc["id"] for doc in result], ["doc-4", "doc-2", "doc-0"])
        self.assertEqual(documents.accesses, [4, 2, 0])
        self.assertEqual(selections[0].duplicate_count, 1)
        self.assertEqual(selections[0].candidate_count, 5)
        self.assertEqual(selections[0].selected_count, 3)
        self.assertFalse(selections[0].fallback_used)
        llm.assert_consumed()

    async def test_reranker_validation_empty_candidates_zero_limit_skip_llm(self):
        for case_id, candidate_count, limit in [
            ("reranker.boundary.empty_candidates", 0, 3),
            ("reranker.boundary.zero_limit", 3, 0),
        ]:
            with self.subTest(case_id=case_id), offline_execution():
                llm = FakeLLM([])
                selections = []
                result = await KnowledgeRAGAgent(llm, StaticRetriever()).rerank_documents(
                    "fixture",
                    CheckedDocuments(candidate_count),
                    top_k=limit,
                    selection_observer=selections.append,
                )
                self.assertEqual(result, [])
                self.assertEqual(selections[0].selected_count, 0)
                self.assertFalse(selections[0].fallback_used)
                self.assertEqual(llm.calls, [])

    async def test_reranker_validation_invalid_limit_is_programming_error_without_llm(self):
        for case_id, limit, error in [
            ("reranker.boundary.negative_limit", -1, ValueError),
            ("reranker.boundary.boolean_limit", True, TypeError),
            ("reranker.boundary.string_limit", "3", TypeError),
        ]:
            with self.subTest(case_id=case_id), self.assertRaises(error):
                llm = FakeLLM([])
                await KnowledgeRAGAgent(llm, StaticRetriever()).rerank_documents(
                    "fixture", CheckedDocuments(), top_k=limit
                )
            self.assertEqual(llm.calls, [])

    async def test_reranker_validation_dependency_error_propagates_without_retry(self):
        llm = FakeLLM([RuntimeError("synthetic dependency failure")])
        documents = CheckedDocuments()
        selections = []
        with offline_execution(), self.assertRaises(RuntimeError):
            await KnowledgeRAGAgent(llm, StaticRetriever()).rerank_documents(
                "fixture", documents, selection_observer=selections.append
            )
        self.assertEqual(documents.accesses, [])
        self.assertEqual(selections, [])
        self.assertEqual(len(llm.calls), 1)
        llm.assert_consumed()

    def test_reranker_validation_token_combinations_enforce_invariant(self):
        tokens = ["-1", "0", "1", "2", "99", "abc", ""]
        for limit in [0, 1, 2, 3, 5]:
            for combination in itertools.product(tokens, repeat=3):
                output = ",".join(combination)
                result = validate_reranker_selection(output, 3, limit)
                indices = result.selected_indices
                self.assertTrue(all(0 <= index < 3 for index in indices), output)
                self.assertEqual(len(indices), len(set(indices)), output)
                self.assertLessEqual(len(indices), limit, output)
                if result.fallback_used:
                    self.assertEqual(indices, tuple(range(min(3, limit))), output)
        for output in [None, [0, 1], 1, True, "9" * 5000]:
            with self.subTest(
                case_id="reranker.validation.non_string_or_oversized",
                output_type=type(output).__name__,
            ):
                result = validate_reranker_selection(output, 3, 2)
                self.assertTrue(result.fallback_used)
                self.assertEqual(result.selected_indices, (0, 1))

    async def test_reranker_validation_metadata_is_per_call_under_concurrency(self):
        llm = FakeLLM(["2,1", "-1"])
        agent = KnowledgeRAGAgent(llm, StaticRetriever())
        first, second = [], []
        with offline_execution():
            results = await asyncio.gather(
                agent.rerank_documents(
                    "fixture a", CheckedDocuments(), selection_observer=first.append
                ),
                agent.rerank_documents(
                    "fixture b", CheckedDocuments(), selection_observer=second.append
                ),
            )
        self.assertEqual(first[0].selected_indices, (2, 1))
        self.assertFalse(first[0].fallback_used)
        self.assertEqual(second[0].selected_indices, (0, 1, 2))
        self.assertTrue(second[0].fallback_used)
        self.assertEqual([len(result) for result in results], [2, 3])
        llm.assert_consumed()

    async def test_reranker_validation_process_fallback_keeps_generation_context(self):
        llm = FakeLLM(["fixture rewrite", "abc", "fixture answer"])
        retriever = StaticRetriever()
        with offline_execution():
            result = await KnowledgeRAGAgent(llm, retriever).process(
                initial_state("fixture question")
            )
        self.assertEqual(result["sub_results"]["knowledge_rag"], "fixture answer")
        self.assertEqual(len(llm.calls), 3)  # Rewrite, rerank, generate; no retry.
        generation_content = llm.calls[2]["messages"][1]["content"]
        for doc in retriever.search("fixture", top_k=5)[:3]:
            self.assertIn(doc["content"], generation_content)
        llm.assert_consumed()


def case_test(output, expected, fallback, invalid_indices, duplicate_count):
    async def test(self):
        documents = CheckedDocuments()
        original = list(documents)
        llm = FakeLLM([output])
        selections = []
        with offline_execution():
            result = await KnowledgeRAGAgent(llm, StaticRetriever()).rerank_documents(
                "fixture query", documents, top_k=3, selection_observer=selections.append
            )
        self.assertEqual([doc["id"] for doc in result], [f"doc-{i}" for i in expected])
        self.assertEqual(documents.accesses, expected)
        self.assertEqual(list(documents), original)
        self.assertEqual(len(result), len({doc["id"] for doc in result}))
        self.assertLessEqual(len(result), 3)
        selection = selections[0]
        self.assertEqual(selection.selected_indices, tuple(expected))
        self.assertEqual(selection.invalid_indices, tuple(invalid_indices))
        self.assertEqual(selection.duplicate_count, duplicate_count)
        self.assertIs(selection.fallback_used, fallback)
        self.assertEqual(len(llm.calls), 1)
        llm.assert_consumed()

    return test


for case_id, output, expected, fallback, invalid_indices, duplicate_count in CASES:
    test = case_test(output, expected, fallback, invalid_indices, duplicate_count)
    test.__doc__ = case_id + ": only validated, unique, bounded indices may execute"
    setattr(RerankerTests, "test_" + case_id.replace(".", "_"), test)
