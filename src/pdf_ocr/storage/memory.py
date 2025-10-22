"""In-memory object storage for tests."""

from __future__ import annotations

from .base import ObjectStorage


class InMemoryObjectStorage(ObjectStorage):
    def __init__(self) -> None:
        self._objects: dict[str, bytes] = {}

    def put_object(self, key: str, data: bytes, content_type: str) -> None:
        self._objects[key] = data

    def get_object(self, key: str) -> bytes:
        return self._objects[key]

    def delete_object(self, key: str) -> None:
        self._objects.pop(key, None)


__all__ = ["InMemoryObjectStorage"]
