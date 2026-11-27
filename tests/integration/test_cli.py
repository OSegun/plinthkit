"""The ``plinthkit`` command, driven through Typer's test runner."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from plinthkit import __version__
from plinthkit.cli.prompts import PROMPT_TEXT
from plinthkit.main import app

runner = CliRunner()


@pytest.fixture(autouse=True)
def in_tmp_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.chdir(tmp_path)
    return tmp_path


def test_asks_only_for_the_project_name(tmp_path: Path) -> None:
    result = runner.invoke(app, [], input="Customer-Intelligence-Platform\n")
    assert result.exit_code == 0, result.output
    assert result.output.count(PROMPT_TEXT) == 1
    assert result.output.count("?") == 0  # no other questions
    assert "PLINTHKIT" in result.output
    assert "Project successfully created!" in result.output
    assert "cd customer-intelligence-platform" in result.output
    assert "uv run python -m customer_intelligence_platform" in result.output
    assert (tmp_path / "customer-intelligence-platform" / "pyproject.toml").is_file()


def test_shows_every_progress_step(tmp_path: Path) -> None:
    result = runner.invoke(app, ["demo-project"])
    assert result.exit_code == 0, result.output
    for label in (
        "Creating project structure",
        "Creating configuration files",
        "Creating application modules",
        "Creating tests",
        "Creating data engineering modules",
        "Creating data science modules",
        "Creating MLOps modules",
        "Creating AI engineering modules",
        "Creating streaming modules",
        "Creating Docker, CI/CD and deployment templates",
        "Creating documentation",
        "Validating generated files",
    ):
        assert label in result.output


def test_name_argument_skips_the_prompt(tmp_path: Path) -> None:
    result = runner.invoke(app, ["demo-project"])
    assert result.exit_code == 0, result.output
    assert PROMPT_TEXT not in result.output
    assert (tmp_path / "demo-project").is_dir()


def test_existing_directory_is_protected(tmp_path: Path) -> None:
    existing = tmp_path / "demo-project"
    existing.mkdir()
    (existing / "work.txt").write_text("important")
    result = runner.invoke(app, ["demo-project"])
    assert result.exit_code == 1
    assert "already exists" in result.output
    assert [p.name for p in existing.iterdir()] == ["work.txt"]
    assert (existing / "work.txt").read_text() == "important"


def test_invalid_name_argument_fails_cleanly(tmp_path: Path) -> None:
    result = runner.invoke(app, ["bad/name"])
    assert result.exit_code == 1
    assert "unsupported characters" in result.output
    assert list(tmp_path.iterdir()) == []


def test_three_invalid_answers_exit_with_error(tmp_path: Path) -> None:
    result = runner.invoke(app, [], input="1abc\nclass\njson\n")
    assert result.exit_code == 1
    assert result.output.count(PROMPT_TEXT) == 3
    assert list(tmp_path.iterdir()) == []


def test_closed_input_cancels_without_writing(tmp_path: Path) -> None:
    result = runner.invoke(app, [], input="")
    assert result.exit_code == 130
    assert "Cancelled" in result.output
    assert list(tmp_path.iterdir()) == []


def test_version_option() -> None:
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip() == f"plinthkit {__version__}"


def test_module_entry_point_matches_console_script() -> None:
    from plinthkit.__main__ import app as module_app

    assert module_app is app
