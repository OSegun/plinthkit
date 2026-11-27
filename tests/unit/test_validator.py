"""Pre- and post-generation validation."""

from pathlib import Path, PurePosixPath

import pytest

from plinthkit.core.exceptions import OutputValidationError, TargetExistsError, TemplateError
from plinthkit.generator import validator


def _write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def valid_project(tmp_path: Path) -> Path:
    _write(tmp_path, "src/app/__init__.py", '"""App."""\n')
    _write(tmp_path, "src/app/core/__init__.py", "")
    _write(tmp_path, "src/app/core/config.py", "from ..helpers import x\n")
    _write(tmp_path, "src/app/helpers.py", "x = 1\n")
    _write(tmp_path, "configs/base.yaml", "a: 1\n")
    _write(tmp_path, "pyproject.toml", "[project]\nname = 'app'\n")
    _write(tmp_path, "data.json", '{"a": 1}')
    return tmp_path


def test_valid_project_passes(valid_project: Path) -> None:
    validator.validate_output(valid_project, "app")


@pytest.mark.parametrize(
    ("relative", "text", "message"),
    [
        ("configs/bad.yaml", "a: [1, 2\n", "configs/bad.yaml"),
        ("src/app/broken.py", "def (:\n", "src/app/broken.py"),
        ("settings.toml", "a = \n", "settings.toml"),
        ("x.json", "{oops}", "x.json"),
        ("src/app/deep/module.py", "x = 1\n", "src/app/deep/__init__.py is missing"),
        ("src/app/core/up.py", "from .... import x\n", "goes above the top-level package"),
        ("src/app/core/gone.py", "from ..missing import x\n", "cannot resolve"),
    ],
)
def test_problems_are_reported(valid_project: Path, relative: str, text: str, message: str) -> None:
    _write(valid_project, relative, text)
    with pytest.raises(OutputValidationError, match=message):
        validator.validate_output(valid_project, "app")


def test_missing_package_root_is_reported(tmp_path: Path) -> None:
    with pytest.raises(OutputValidationError, match=r"__init__.py is missing"):
        validator.validate_output(tmp_path, "app")


def test_existing_target_is_refused(tmp_path: Path) -> None:
    with pytest.raises(TargetExistsError, match="already exists"):
        validator.ensure_target_available(tmp_path)
    validator.ensure_target_available(tmp_path / "new")


def test_two_groups_cannot_produce_the_same_file() -> None:
    owner: dict[PurePosixPath, str] = {}
    validator.ensure_no_collisions(owner, PurePosixPath("README.md"), "base")
    with pytest.raises(TemplateError, match="both produce"):
        validator.ensure_no_collisions(owner, PurePosixPath("README.md"), "docs")


def test_kept_directories_must_stay_empty() -> None:
    with pytest.raises(TemplateError, match="data/raw"):
        validator.ensure_kept_directories_are_empty(
            [PurePosixPath("data/raw")], [PurePosixPath("data/raw/sample.csv")]
        )
