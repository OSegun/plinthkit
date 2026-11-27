"""Shared fixtures for the plinthkit test suite."""

import os
import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest

from plinthkit.generator.engine import ProjectGenerator
from plinthkit.utils.naming import normalize_project_name

FIXTURES = Path(__file__).parent / "fixtures"
FIXED_EPOCH = "1767225600"  # 2026-01-01T00:00:00Z


@pytest.fixture(autouse=True)
def fixed_epoch(monkeypatch: pytest.MonkeyPatch) -> None:
    """Make the generated copyright year deterministic."""
    monkeypatch.setenv("SOURCE_DATE_EPOCH", FIXED_EPOCH)


@pytest.fixture
def minimal_templates() -> Path:
    """A tiny, read-only template set used to test the engine in isolation."""
    return FIXTURES / "templates"


@pytest.fixture
def template_copy(tmp_path: Path, minimal_templates: Path) -> Path:
    """A writable copy of the minimal templates, for tests that break them."""
    destination = tmp_path / "templates"
    shutil.copytree(minimal_templates, destination)
    return destination


@pytest.fixture(scope="session")
def generated_project(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Path]:
    """A project generated once from the bundled templates, shared by read-only tests."""
    previous = os.environ.get("SOURCE_DATE_EPOCH")
    os.environ["SOURCE_DATE_EPOCH"] = FIXED_EPOCH
    try:
        parent = tmp_path_factory.mktemp("generated")
        names = normalize_project_name("Customer-Intelligence-Platform")
        result = ProjectGenerator().generate(names, parent)
        yield result.target
    finally:
        if previous is None:
            os.environ.pop("SOURCE_DATE_EPOCH", None)
        else:
            os.environ["SOURCE_DATE_EPOCH"] = previous
