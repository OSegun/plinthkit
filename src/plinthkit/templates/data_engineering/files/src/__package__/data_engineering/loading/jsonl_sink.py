"""Write records to a JSON Lines file (one JSON object per line)."""

import json
from collections.abc import Iterable
from pathlib import Path

from ...domain.interfaces.data_io import Record


class JsonlSink:
    """A :class:`DataSink` that writes records to a ``.jsonl`` file.

    Writes go to a temporary file that replaces the target only when complete,
    so readers never see a half-written file.
    """

    def __init__(self, path: Path) -> None:
        self.path = path

    def write(self, records: Iterable[Record]) -> int:
        """Write all records and return how many were written."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        count = 0
        with temporary.open("w", encoding="utf-8") as handle:
            for record in records:
                handle.write(json.dumps(record, default=str, ensure_ascii=False) + "\n")
                count += 1
        temporary.replace(self.path)
        return count
