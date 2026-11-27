"""Event envelope shared by producers and consumers."""

from datetime import UTC, datetime
from typing import Any, Self
from uuid import uuid4

from pydantic import BaseModel, Field


def _now() -> datetime:
    return datetime.now(tz=UTC)


class Event(BaseModel):
    """One event on a stream.

    ``event_id`` lets consumers drop duplicates, because most brokers deliver
    at least once. ``occurred_at`` is when the event happened, which can be
    earlier than when it was received.
    """

    event_id: str = Field(default_factory=lambda: uuid4().hex)
    event_type: str = Field(min_length=1)
    occurred_at: datetime = Field(default_factory=_now)
    payload: dict[str, Any] = Field(default_factory=dict)

    def to_bytes(self) -> bytes:
        """Serialise to UTF-8 JSON for a broker."""
        return self.model_dump_json().encode("utf-8")

    @classmethod
    def from_bytes(cls, data: bytes) -> Self:
        """Parse an event from UTF-8 JSON."""
        return cls.model_validate_json(data)
