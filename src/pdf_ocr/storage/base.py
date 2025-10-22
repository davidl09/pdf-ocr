"""Object storage abstractions."""

from __future__ import annotations

from typing import Protocol


class ObjectStorage(Protocol):
    """Minimal interface required for storing artefacts."""

    def put_object(self, key: str, data: bytes, content_type: str) -> None:
        ...

    def get_object(self, key: str) -> bytes:
        ...

    def delete_object(self, key: str) -> None:
        ...
