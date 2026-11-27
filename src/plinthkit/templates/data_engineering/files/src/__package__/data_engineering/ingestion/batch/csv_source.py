"""Read records from a CSV file.

Uses the standard library so ingestion works without extra dependencies.
For large files or columnar formats, install the ``data`` extra and use
pandas, pyarrow or duckdb behind the same ``DataSource`` protocol.
"""

import csv
from collections.abc import Iterator
from pathlib import Path

from ....core.exceptions import DataValidationError
from ....domain.interfaces.data_io import Record


class CsvSource:
    """A :class:`DataSource` that yields one dict per CSV row."""

    def __init__(self, path: Path, *, encoding: str = "utf-8", delimiter: str = ",") -> None:
        self.path = path
        self.encoding = encoding
        self.delimiter = delimiter

    def read(self) -> Iterator[Record]:
        """Yield rows as dicts keyed by the header row.

        Raises:
            DataValidationError: If the file is missing or has no header row.
        """
        if not self.path.is_file():
            raise DataValidationError(f"CSV file not found: {self.path}")
        with self.path.open(newline="", encoding=self.encoding) as handle:
            reader = csv.DictReader(handle, delimiter=self.delimiter)
            if not reader.fieldnames:
                raise DataValidationError(f"CSV file has no header row: {self.path}")
            yield from reader
