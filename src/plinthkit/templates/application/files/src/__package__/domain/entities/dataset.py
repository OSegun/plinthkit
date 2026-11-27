"""Dataset entity: a named, versioned reference to data at a location."""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

DataLayer = Literal["raw", "external", "interim", "processed", "curated"]


class Dataset(BaseModel):
    """A dataset in one of the project's data layers.

    The layer names match the folders under ``data/``: raw data arrives
    unchanged, is cleaned into interim and processed data, and curated data
    is ready for analysis, training or serving.
    """

    name: str = Field(min_length=1)
    layer: DataLayer
    location: Path
    version: str = "1"
    description: str = ""

    def path_under(self, data_dir: Path) -> Path:
        """Return the dataset's path inside ``data_dir/<layer>/`` when relative."""
        if self.location.is_absolute():
            return self.location
        return data_dir / self.layer / self.location
