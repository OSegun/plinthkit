"""File-system operations used during generation.

Generation writes into a hidden staging directory next to the target and only
renames it into place once every file is written and validated. If anything
fails, the staging directory is deleted, so a half-generated project is never
left behind.
"""

import shutil
import stat
import sys
import tempfile
from pathlib import Path

from plinthkit.core.constants import KEEP_FILENAME
from plinthkit.core.exceptions import GenerationError, TargetExistsError


def ensure_directory(path: Path) -> None:
    """Create ``path`` and any missing parents.

    Raises:
        GenerationError: If the directory cannot be created.
    """
    try:
        path.mkdir(parents=True, exist_ok=True)
    except FileExistsError as exc:
        raise GenerationError(f"{path} exists but is not a directory.") from exc
    except PermissionError as exc:
        raise GenerationError(f"Permission denied creating {path}.") from exc
    except OSError as exc:
        raise GenerationError(f"Could not create {path}: {exc.strerror or exc}") from exc


def create_staging_directory(parent: Path, name: str) -> Path:
    """Create a hidden, uniquely named staging directory inside ``parent``.

    Staging next to the target (not in the system temp folder) keeps the final
    rename on one file system, which makes it a single fast operation.
    """
    try:
        return Path(tempfile.mkdtemp(prefix=f".{name}-", suffix=".plinthkit-tmp", dir=parent))
    except PermissionError as exc:
        raise GenerationError(f"Permission denied: cannot write to {parent}.") from exc
    except OSError as exc:
        raise GenerationError(f"Cannot write to {parent}: {exc.strerror or exc}") from exc


def write_bytes(path: Path, data: bytes) -> None:
    """Write ``data`` to ``path``, creating parent directories."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    if path.suffix == ".sh":
        mode = path.stat().st_mode
        path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def create_kept_directory(path: Path) -> None:
    """Create a directory containing an empty ``.gitkeep`` file."""
    path.mkdir(parents=True, exist_ok=True)
    (path / KEEP_FILENAME).write_bytes(b"")


def promote(staging: Path, target: Path) -> None:
    """Move the finished staging directory to its final name.

    Raises:
        TargetExistsError: If the target appeared while generation was running.
    """
    if target.exists() or target.is_symlink():
        raise TargetExistsError(
            f"Directory '{target.name}' was created by something else during generation. "
            "Nothing was overwritten."
        )
    staging.rename(target)


def remove_tree(path: Path) -> None:
    """Delete ``path`` recursively, clearing read-only flags that block deletion on Windows."""
    if not path.exists():
        return

    def _retry_writable(func, failed_path, *_):  # type: ignore[no-untyped-def]
        Path(failed_path).chmod(stat.S_IWRITE)
        func(failed_path)

    if sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_retry_writable)
    else:  # pragma: no cover - exercised on Python 3.11 only
        shutil.rmtree(path, onerror=_retry_writable)
