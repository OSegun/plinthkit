"""Tumbling-window aggregation.

A tumbling window splits time into fixed, non-overlapping intervals (for
example every 60 seconds) and aggregates the events in each interval.
"""

from collections import Counter
from collections.abc import Iterable
from datetime import UTC, datetime

from ..schemas.event import Event


def window_start(moment: datetime, window_seconds: int) -> datetime:
    """Return the start of the tumbling window that contains ``moment`` (in UTC)."""
    timestamp = moment.astimezone(UTC).timestamp()
    return datetime.fromtimestamp(timestamp - timestamp % window_seconds, tz=UTC)


def count_by_window(
    events: Iterable[Event], window_seconds: int
) -> dict[tuple[datetime, str], int]:
    """Count events per (window start, event type).

    Raises:
        ValueError: If ``window_seconds`` is not positive.
    """
    if window_seconds <= 0:
        raise ValueError("window_seconds must be positive.")
    counts: Counter[tuple[datetime, str]] = Counter(
        (window_start(event.occurred_at, window_seconds), event.event_type) for event in events
    )
    return dict(sorted(counts.items()))
