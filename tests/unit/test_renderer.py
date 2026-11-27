"""Template rendering."""

from pathlib import Path, PurePosixPath

import pytest

from plinthkit.core.config import TemplateContext
from plinthkit.core.exceptions import TemplateError
from plinthkit.generator.renderer import TemplateRenderer


@pytest.fixture
def renderer() -> TemplateRenderer:
    return TemplateRenderer(
        TemplateContext(
            project_name="my-app", package_name="my_app", display_name="My App", year=2026
        )
    )


def test_variables_are_injected(renderer: TemplateRenderer) -> None:
    text = renderer.render_text("{{ display_name }} / {{ package_name }} / {{ year }}")
    assert text == "My App / my_app / 2026"


def test_defaults_are_available(renderer: TemplateRenderer) -> None:
    assert renderer.render_text("{{ min_python }} {{ env_prefix }}") == "3.11 APP_"


def test_trailing_newline_is_kept(renderer: TemplateRenderer) -> None:
    assert renderer.render_text("x\n") == "x\n"


def test_undefined_variable_is_an_error(renderer: TemplateRenderer) -> None:
    with pytest.raises(TemplateError, match=r"demo.txt"):
        renderer.render_text("{{ typo_name }}", origin="demo.txt")


def test_syntax_error_is_reported(renderer: TemplateRenderer) -> None:
    with pytest.raises(TemplateError):
        renderer.render_text("{% if %}")


def test_raw_blocks_protect_other_template_syntax(renderer: TemplateRenderer) -> None:
    rendered = renderer.render_text("{% raw %}${{ github.ref }}{% endraw %}")
    assert rendered == "${{ github.ref }}"


def test_rendered_files_get_lf_line_endings(renderer: TemplateRenderer, tmp_path: Path) -> None:
    source = tmp_path / "a.txt.j2"
    source.write_bytes(b"{{ package_name }}\r\nnext\r\n")
    assert renderer.produce(source, PurePosixPath("a.txt.j2")) == b"my_app\nnext\n"


def test_copied_text_files_are_not_rendered(renderer: TemplateRenderer, tmp_path: Path) -> None:
    source = tmp_path / "ci.yaml"
    source.write_bytes(b"ref: ${{ github.ref }}\r\n")
    assert renderer.produce(source, PurePosixPath("ci.yaml")) == b"ref: ${{ github.ref }}\n"


def test_binary_files_are_copied_byte_for_byte(renderer: TemplateRenderer, tmp_path: Path) -> None:
    payload = b"\x89PNG\r\n\x1a\n\x00\x01\r\n"
    source = tmp_path / "logo.png"
    source.write_bytes(payload)
    assert renderer.produce(source, PurePosixPath("logo.png")) == payload


def test_non_utf8_template_is_rejected(renderer: TemplateRenderer, tmp_path: Path) -> None:
    source = tmp_path / "bad.txt.j2"
    source.write_bytes(b"\xff\xfe\xfa")
    with pytest.raises(TemplateError, match="UTF-8"):
        renderer.produce(source, PurePosixPath("bad.txt.j2"))
