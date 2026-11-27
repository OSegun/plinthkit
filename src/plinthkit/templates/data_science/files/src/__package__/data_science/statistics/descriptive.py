"""Descriptive statistics with the standard library."""

import statistics
from collections.abc import Iterable

from pydantic import BaseModel


class Summary(BaseModel):
    """Summary statistics for one numeric column."""

    count: int
    mean: float
    median: float
    std_dev: float
    minimum: float
    maximum: float


def summarize(values: Iterable[float | int | None]) -> Summary:
    """Summarise numeric values, ignoring ``None``.

    The standard deviation is the sample standard deviation, and is ``0.0``
    when there is only one value.

    Raises:
        ValueError: If there are no numeric values.
    """
    numbers = [float(v) for v in values if v is not None]
    if not numbers:
        raise ValueError("summarize() needs at least one numeric value.")
    return Summary(
        count=len(numbers),
        mean=statistics.fmean(numbers),
        median=statistics.median(numbers),
        std_dev=statistics.stdev(numbers) if len(numbers) > 1 else 0.0,
        minimum=min(numbers),
        maximum=max(numbers),
    )
