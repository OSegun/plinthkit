"""Template path translation and bundled template resolution."""

from pathlib import PurePosixPath

import pytest

from plinthkit.core.constants import MANIFEST_FILENAME
from plinthkit.utils.paths import is_rendered_template, output_path_for, templates_root


@pytest.mark.parametrize(
    ("template", "expected"),
    [
        ("README.md.j2", "README.md"),
        ("Dockerfile", "Dockerfile"),
        ("dot-gitignore", ".gitignore"),
        ("dot-env.example.j2", ".env.example"),
        ("dot-github/workflows/ci.yaml.j2", ".github/workflows/ci.yaml"),
        ("src/__package__/main.py.j2", "src/my_app/main.py"),
        ("src/__package__/core/config.py", "src/my_app/core/config.py"),
        ("docs/dot-notes/a.j2.txt", "docs/.notes/a.j2.txt"),
    ],
)
def test_output_path_translation(template: str, expected: str) -> None:
    assert output_path_for(PurePosixPath(template), "my_app") == PurePosixPath(expected)


def test_only_j2_files_are_rendered() -> None:
    assert is_rendered_template(PurePosixPath("a/b.py.j2"))
    assert not is_rendered_template(PurePosixPath("a/b.py"))
    assert not is_rendered_template(PurePosixPath("a.j2/b.txt"))


def test_bundled_templates_are_found_inside_the_package() -> None:
    root = templates_root()
    assert root.is_dir()
    assert root.parent.name == "plinthkit"
    groups = {p.name for p in root.iterdir() if (p / MANIFEST_FILENAME).is_file()}
    assert {
        "base",
        "configuration",
        "application",
        "tests",
        "data_engineering",
        "data_science",
        "mlops",
        "ai_engineering",
        "rag",
        "agents",
        "streaming",
        "deployment",
        "documentation",
    } <= groups
