"""A strict scripted async LLM with recorded inputs and no provider connection."""

from collections.abc import Sequence
from typing import Any

from langchain_core.messages import AIMessage


def message_snapshot(messages: Sequence[Any]) -> list[dict[str, Any]]:
    return [{"type": message.type, "content": message.content} for message in messages]


class FakeLLM:
    def __init__(self, outputs: Sequence[str | Exception]):
        self._outputs = list(outputs)
        self._cursor = 0
        self.calls: list[dict[str, Any]] = []

    async def ainvoke(self, messages: Sequence[Any]) -> AIMessage:
        if self._cursor >= len(self._outputs):
            raise AssertionError("FakeLLM script exhausted: unexpected LLM call")
        output = self._outputs[self._cursor]
        self._cursor += 1
        call = {"messages": message_snapshot(messages)}
        self.calls.append(call)
        if isinstance(output, Exception):
            call["error_type"] = type(output).__name__
            raise output
        call["response_content"] = output
        return AIMessage(content=output)

    def assert_consumed(self) -> None:
        if self._cursor != len(self._outputs):
            raise AssertionError("FakeLLM has unused scripted outputs")
