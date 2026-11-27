"""Record cleaning helpers."""

import re
from collections.abc import Iterable, Sequence

from ...domain.interfaces.data_io import Record

_NON_WORD = re.compile(r"[^0-9a-zA-Z]+")


def snake_case(name: str) -> str:
    """Convert a column name such as ``"Order Date"`` to ``"order_date"``."""
    return _NON_WORD.sub("_", name.strip()).strip("_").lower()


def standardize_columns(records: Iterable[Record]) -> list[Record]:
    """Return records with snake_case column names."""
    return [{snake_case(key): value for key, value in record.items()} for record in records]


def drop_incomplete(records: Iterable[Record], required: Sequence[str]) -> list[Record]:
    """Return only records where every required column has a non-empty value."""
    return [r for r in records if all(r.get(column) not in (None, "") for column in required)]
