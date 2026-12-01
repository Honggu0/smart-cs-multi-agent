"""Controlled retrieval/Redis boundaries, explicitly not real service evaluations."""

from typing import Any


class StaticRetriever:
    def __init__(self):
        self.calls: list[dict[str, Any]] = []
        self.documents = [
            {"id": "fixture-doc-a", "source": "synthetic.txt", "content": "fixture fact"}
        ]

    def search(self, query: str, top_k: int = 5) -> list[dict[str, Any]]:
        self.calls.append({"query": query, "top_k": top_k})
        return [dict(doc) for doc in self.documents[:top_k]]


class RecordingRedis:
    """Minimal list operations only; deliberately makes no TTL claims."""

    def __init__(self):
        self.rows: dict[str, list[str]] = {}
        self.operations: list[dict[str, Any]] = []

    async def rpush(self, key: str, value: str) -> None:
        self.operations.append({"operation": "rpush", "key": key})
        self.rows.setdefault(key, []).append(value)

    async def ltrim(self, key: str, start: int, end: int) -> None:
        self.operations.append({"operation": "ltrim", "key": key})
        self.rows[key] = self.rows.get(key, [])[start : None if end == -1 else end + 1]

    async def expire(self, key: str, seconds: int) -> None:
        self.operations.append({"operation": "expire", "key": key, "seconds": seconds})

    async def lrange(self, key: str, start: int, end: int) -> list[str]:
        self.operations.append({"operation": "lrange", "key": key})
        return self.rows.get(key, [])[start : None if end == -1 else end + 1]
