"""File-system helpers: staging, writing, promotion and cleanup."""

import stat
import sys
from pathlib import Path

import pytest

from plinthkit.core.exceptions import GenerationError, TargetExistsError
from plinthkit.generator import filesystem


def test_write_bytes_creates_parent_directories(tmp_path: Path) -> None:
    target = tmp_path / "a" / "b" / "c.txt"
    filesystem.write_bytes(target, b"hello")
    assert target.read_bytes() == b"hello"


@pytest.mark.skipif(sys.platform == "win32", reason="POSIX permission bits")
def test_shell_scripts_are_made_executable(tmp_path: Path) -> None:
    target = tmp_path / "setup.sh"
    filesystem.write_bytes(target, b"#!/bin/sh\n")
    assert target.stat().st_mode & stat.S_IXUSR


def test_kept_directory_contains_gitkeep(tmp_path: Path) -> None:
    filesystem.create_kept_directory(tmp_path / "data" / "raw")
    assert (tmp_path / "data" / "raw" / ".gitkeep").read_bytes() == b""


def test_staging_directory_is_hidden_and_unique(tmp_path: Path) -> None:
    first = filesystem.create_staging_directory(tmp_path, "demo")
    second = filesystem.create_staging_directory(tmp_path, "demo")
    assert first != second
    assert first.name.startswith(".demo-")
    assert first.parent == tmp_path


def test_staging_failure_becomes_generation_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def deny(*_args: object, **_kwargs: object) -> str:
        raise PermissionError(13, "Permission denied")

    monkeypatch.setattr(filesystem.tempfile, "mkdtemp", deny)
    with pytest.raises(GenerationError, match="Permission denied"):
        filesystem.create_staging_directory(tmp_path, "demo")


def test_promote_moves_staging_into_place(tmp_path: Path) -> None:
    staging = tmp_path / ".staging"
    staging.mkdir()
    (staging / "file.txt").write_text("x")
    filesystem.promote(staging, tmp_path / "final")
    assert (tmp_path / "final" / "file.txt").read_text() == "x"
    assert not staging.exists()


def test_promote_never_overwrites(tmp_path: Path) -> None:
    staging = tmp_path / ".staging"
    staging.mkdir()
    existing = tmp_path / "final"
    existing.mkdir()
    (existing / "keep.txt").write_text("mine")
    with pytest.raises(TargetExistsError):
        filesystem.promote(staging, existing)
    assert (existing / "keep.txt").read_text() == "mine"


def test_remove_tree_handles_read_only_files(tmp_path: Path) -> None:
    folder = tmp_path / "tree"
    folder.mkdir()
    locked = folder / "locked.txt"
    locked.write_text("x")
    locked.chmod(stat.S_IREAD)
    filesystem.remove_tree(folder)
    assert not folder.exists()


def test_remove_tree_ignores_missing_paths(tmp_path: Path) -> None:
    filesystem.remove_tree(tmp_path / "missing")


def test_ensure_directory_rejects_a_file(tmp_path: Path) -> None:
    blocker = tmp_path / "blocker"
    blocker.write_text("x")
    with pytest.raises(GenerationError):
        filesystem.ensure_directory(blocker / "child")
