"""Data quality checks over lists of records.

Each check returns a :class:`QualityResult` instead of raising, so a pipeline
can run every check, report all failures together, and then decide whether to
stop (see :func:`raise_on_failure`).
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field

from ...core.exceptions import DataValidationError
from ...domain.interfaces.data_io import Record


@dataclass(frozen=True)
class QualityResult:
    """Outcome of one quality check."""

    check: str
    passed: bool
    failures: int = 0
    details: list[str] = field(default_factory=list)


def check_not_null(records: Sequence[Record], columns: Sequence[str]) -> QualityResult:
    """Fail for every row where a column is missing, ``None`` or an empty string."""
    details = [
        f"row {index}: {column} is empty"
        for index, record in enumerate(records)
        for column in columns
        if record.get(column) in (None, "")
    ]
    return QualityResult("not_null", not details, len(details), details)


def check_unique(records: Sequence[Record], key: str) -> QualityResult:
    """Fail for every value of ``key`` that appears more than once."""
    counts = Counter(record.get(key) for record in records)
    details = [f"{key}={value!r} appears {n} times" for value, n in counts.items() if n > 1]
    return QualityResult("unique", not details, len(details), details)


def check_row_count(records: Sequence[Record], minimum: int = 1) -> QualityResult:
    """Fail when there are fewer than ``minimum`` rows."""
    passed = len(records) >= minimum
    details = [] if passed else [f"expected at least {minimum} rows, got {len(records)}"]
    return QualityResult("row_count", passed, 0 if passed else 1, details)


def raise_on_failure(results: Sequence[QualityResult]) -> None:
    """Raise :class:`DataValidationError` listing every failed check."""
    failed = [result for result in results if not result.passed]
    if failed:
        lines = [f"{r.check}: {'; '.join(r.details[:5])}" for r in failed]
        raise DataValidationError("Data quality checks failed:\n" + "\n".join(lines))
