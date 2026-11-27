"""In-memory broker for local development and tests.

It mimics the publish and consume calls of a real broker without a network,
so streaming code can be tested before Kafka or another broker is chosen.
"""

from collections import defaultdict, deque
from collections.abc import Iterator

from ..schemas.event import Event


class InMemoryBroker:
    """Topics held as in-memory queues."""

    def __init__(self) -> None:
        self._topics: dict[str, deque[bytes]] = defaultdict(deque)

    def publish(self, topic: str, event: Event) -> None:
        """Append an event to ``topic``."""
        self._topics[topic].append(event.to_bytes())

    def consume(self, topic: str, max_events: int | None = None) -> Iterator[Event]:
        """Yield and remove events from ``topic`` in publish order."""
        queue = self._topics[topic]
        taken = 0
        while queue and (max_events is None or taken < max_events):
            yield Event.from_bytes(queue.popleft())
            taken += 1

    def size(self, topic: str) -> int:
        """Return the number of events waiting on ``topic``."""
        return len(self._topics[topic])
