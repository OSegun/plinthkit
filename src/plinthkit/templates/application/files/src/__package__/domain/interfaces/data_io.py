"""Ports for reading and writing records.

Domain and application code depend on these protocols, not on concrete
readers and writers, so a CSV source can later be swapped for a database or
an API without changing the code that uses it.
"""

from collections.abc import Iterable, Iterator
from typing import Any, Protocol, runtime_checkable

Record = dict[str, Any]


@runtime_checkable
class DataSource(Protocol):
    """Anything that yields records."""

    def read(self) -> Iterator[Record]:
        """Yield records one at a time."""
        ...


@runtime_checkable
class DataSink(Protocol):
    """Anything that stores records."""

    def write(self, records: Iterable[Record]) -> int:
        """Store records and return how many were written."""
        ...
