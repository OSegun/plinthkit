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
        "Creating AI engineering core modules",
        "Creating RAG modules",
        "Creating agentic AI modules",
        "Creating streaming modules",
        "Creating Docker, CI/CD and deployment templates",
        "Creating documentation",
        "Validating generated files",
    ):
        assert label in result.output
    assert "Modules: all (default)" in result.output


@pytest.mark.parametrize(
    "args",
    [
        ["demo-project", "--type", "rag", "--type", "agentic"],
        ["demo-project", "-t", "rag,agentic"],
        ["demo-project", "-t", "agentic", "-t", "RAG"],
    ],
)
def test_type_flag_limits_the_modules(tmp_path: Path, args: list[str]) -> None:
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    assert "Modules: Retrieval-augmented generation (RAG), Agentic AI" in result.output
    assert "Creating RAG modules" in result.output
    assert "Creating agentic AI modules" in result.output
    assert "Creating MLOps modules" not in result.output
    package = tmp_path / "demo-project" / "src" / "demo_project"
    assert (package / "ai" / "rag").is_dir()
    assert (package / "ai" / "agents").is_dir()
    assert not (package / "mlops").exists()
    assert not (package / "data_engineering").exists()


def test_type_flag_works_with_the_prompt(tmp_path: Path) -> None:
    result = runner.invoke(app, ["--type", "mlops"], input="ml-platform\n")
    assert result.exit_code == 0, result.output
    assert result.output.count(PROMPT_TEXT) == 1
    assert (tmp_path / "ml-platform" / "src" / "ml_platform" / "mlops").is_dir()


def test_unknown_type_fails_before_asking_for_a_name(tmp_path: Path) -> None:
    result = runner.invoke(app, ["--type", "blockchain"], input="never-used\n")
    assert result.exit_code == 1
    assert "Unknown project type: 'blockchain'" in result.output
    assert PROMPT_TEXT not in result.output
    assert list(tmp_path.iterdir()) == []


def test_help_lists_the_project_types() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "--type" in result.output
    for key in ("data-engineering", "mlops", "rag", "agentic"):
        assert key in result.output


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
