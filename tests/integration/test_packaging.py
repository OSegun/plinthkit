"""Wheel and source distribution contents, and the installed command.

These tests build plinthkit with ``uv build``, inspect both archives, then
install the wheel into a fresh virtual environment and run the installed
``plinthkit`` command from an unrelated directory.
"""

import os
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

import pytest

from plinthkit.utils.paths import templates_root

ROOT = Path(__file__).resolve().parents[2]

pytestmark = [
    pytest.mark.slow,
    pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not installed"),
]


def _run(args: list[str], cwd: Path, **kwargs: object) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        args, cwd=cwd, capture_output=True, text=True, timeout=900, check=False, **kwargs
    )
    assert result.returncode == 0, f"{' '.join(args)}\n{result.stdout}\n{result.stderr}"
    return result


@pytest.fixture(scope="module")
def dist(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("dist")
    _run(["uv", "build", "--out-dir", str(out)], cwd=ROOT)
    return out


def _template_files() -> set[str]:
    root = templates_root()
    return {
        "plinthkit/templates/" + p.relative_to(root).as_posix()
        for p in root.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }


def test_wheel_contains_every_template_and_the_entry_point(dist: Path) -> None:
    (wheel,) = dist.glob("plinthkit-*.whl")
    with zipfile.ZipFile(wheel) as archive:
        names = set(archive.namelist())
        entry_points = next(n for n in names if n.endswith(".dist-info/entry_points.txt"))
        assert "plinthkit = plinthkit.main:app" in archive.read(entry_points).decode()
    missing = _template_files() - names
    assert not missing, f"templates missing from wheel: {sorted(missing)[:10]}"
    assert not any("__pycache__" in name for name in names)


def test_sdist_contains_templates_tests_and_docs(dist: Path) -> None:
    (sdist,) = dist.glob("plinthkit-*.tar.gz")
    with tarfile.open(sdist) as archive:
        names = {name.split("/", 1)[1] for name in archive.getnames() if "/" in name}
    expected = {"src/" + name for name in _template_files()}
    assert not expected - names
    for required in ("pyproject.toml", "README.md", "LICENSE", "docs/templates.md"):
        assert required in names
    assert any(name.startswith("tests/unit/") for name in names)


def test_installed_cli_generates_project_from_unrelated_directory(
    dist: Path, tmp_path: Path
) -> None:
    (wheel,) = dist.glob("plinthkit-*.whl")
    venv = tmp_path / "venv"
    _run(["uv", "venv", str(venv), "--python", sys.executable], cwd=tmp_path)
    scripts = venv / ("Scripts" if os.name == "nt" else "bin")
    python = scripts / ("python.exe" if os.name == "nt" else "python")
    _run(["uv", "pip", "install", "--python", str(python), str(wheel)], cwd=tmp_path)

    workdir = tmp_path / "somewhere" / "else"
    workdir.mkdir(parents=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    env.pop("VIRTUAL_ENV", None)

    located = _run(
        [
            str(python),
            "-c",
            "from plinthkit.utils.paths import templates_root; print(templates_root())",
        ],
        cwd=workdir,
        env=env,
    )
    assert (
        Path(located.stdout.strip()).is_relative_to(venv.resolve()) or str(venv) in located.stdout
    )

    plinthkit = scripts / ("plinthkit.exe" if os.name == "nt" else "plinthkit")
    result = _run([str(plinthkit), "--version"], cwd=workdir, env=env)
    assert result.stdout.startswith("plinthkit ")

    _run([str(plinthkit)], cwd=workdir, env=env, input="Installed Check\n")
    project = workdir / "installed-check"
    assert (project / "src" / "installed_check" / "main.py").is_file()
    assert (project / ".github" / "workflows" / "ci.yaml").is_file()
