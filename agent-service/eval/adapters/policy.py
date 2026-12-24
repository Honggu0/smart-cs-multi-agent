"""Execution-policy comparisons, separate from Intent model-quality evaluation."""

from eval.adapters.integration import execute as execute_graph


async def execute(case):
    return await execute_graph(case, observe_policy=True)
