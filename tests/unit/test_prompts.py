"""The project-name prompt."""

import io

import pytest
from rich.console import Console

from plinthkit.cli.prompts import PROMPT_TEXT, ask_project_name
from plinthkit.core.exceptions import InvalidProjectNameError
from plinthkit.utils.naming import normalize_project_name


def _console() -> Console:
    return Console(file=io.StringIO(), force_terminal=False, width=100)


def test_returns_first_valid_answer(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("my-app\n"))
    names = ask_project_name(_console(), normalize_project_name)
    assert names.directory_name == "my-app"


def test_retries_after_invalid_answers(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("bad/name\n2fast\nmy-app\n"))
    console = _console()
    names = ask_project_name(console, normalize_project_name)
    assert names.directory_name == "my-app"
    output = console.file.getvalue()  # type: ignore[attr-defined]
    assert output.count(PROMPT_TEXT) == 3
    assert "unsupported characters" in output


def test_gives_up_after_three_invalid_answers(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.stdin", io.StringIO("a/b\nc/d\ne/f\nnever-read\n"))
    with pytest.raises(InvalidProjectNameError, match="3 attempts"):
        ask_project_name(_console(), normalize_project_name)
