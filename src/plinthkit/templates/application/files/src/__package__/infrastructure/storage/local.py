"""Local file storage confined to one base folder.

Use it for development and tests. Cloud object storage adapters should expose
the same methods so callers do not change when storage moves to the cloud.
"""

from pathlib import Path


class LocalFileStorage:
    """Read and write files under ``base_dir`` only."""

    def __init__(self, base_dir: Path) -> None:
        self._base = base_dir.resolve()

    def _resolve(self, key: str) -> Path:
        """Turn a storage key into a path, refusing keys that escape the base folder."""
        path = (self._base / key).resolve()
        if path != self._base and self._base not in path.parents:
            raise ValueError(f"Key {key!r} points outside the storage folder.")
        return path

    def write_bytes(self, key: str, data: bytes) -> Path:
        """Write ``data`` under ``key`` and return the file path."""
        path = self._resolve(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def read_bytes(self, key: str) -> bytes:
        """Return the bytes stored under ``key``."""
        return self._resolve(key).read_bytes()

    def exists(self, key: str) -> bool:
        """Return True if ``key`` exists."""
        return self._resolve(key).is_file()

    def list_keys(self, prefix: str = "") -> list[str]:
        """Return stored keys under ``prefix``, sorted."""
        root = self._resolve(prefix) if prefix else self._base
        if not root.exists():
            return []
        return sorted(p.relative_to(self._base).as_posix() for p in root.rglob("*") if p.is_file())
