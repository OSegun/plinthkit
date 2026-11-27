"""Validate records against a Pydantic model."""

from collections.abc import Iterable
from dataclasses import dataclass, field
from typing import Generic, TypeVar

from pydantic import BaseModel, ValidationError

from ...domain.interfaces.data_io import Record

ModelT = TypeVar("ModelT", bound=BaseModel)


@dataclass
class ValidationReport(Generic[ModelT]):  # TypeVar form keeps Python 3.11 support
    """Valid records (as model instances) and readable errors for invalid ones."""

    valid: list[ModelT] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def error_rate(self) -> float:
        """Share of records that failed validation (0.0 when there were none)."""
        total = len(self.valid) + len(self.errors)
        return len(self.errors) / total if total else 0.0


def validate_records(records: Iterable[Record], model: type[ModelT]) -> ValidationReport[ModelT]:
    """Validate each record, keeping valid ones and describing invalid ones."""
    report: ValidationReport[ModelT] = ValidationReport()
    for index, record in enumerate(records):
        try:
            report.valid.append(model.model_validate(record))
        except ValidationError as exc:
            problems = "; ".join(
                f"{'.'.join(str(p) for p in error['loc'])}: {error['msg']}"
                for error in exc.errors()
            )
            report.errors.append(f"row {index}: {problems}")
    return report
