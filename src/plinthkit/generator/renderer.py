"""Render template files into output bytes.

Files ending in ``.j2`` are rendered with Jinja2. ``StrictUndefined`` makes a
misspelt variable an error instead of silently producing an empty string.
Other files are copied unchanged, except that Windows line endings in text
files are converted to ``\\n`` so shell scripts and Makefiles work in Linux
containers and CI even when the templates were checked out on Windows.
"""

from pathlib import Path, PurePosixPath

from jinja2 import Environment, StrictUndefined
from jinja2 import TemplateError as JinjaTemplateError

from plinthkit.core.config import TemplateContext
from plinthkit.core.exceptions import TemplateError
from plinthkit.utils.paths import is_rendered_template


class TemplateRenderer:
    """Render templates with a fixed :class:`TemplateContext`."""

    def __init__(self, context: TemplateContext) -> None:
        self._context = context.model_dump()
        # trim_blocks and lstrip_blocks let `{% if %}` tags sit on their own
        # lines without leaving blank lines or indentation in the output.
        self._env = Environment(
            undefined=StrictUndefined,
            keep_trailing_newline=True,
            trim_blocks=True,
            lstrip_blocks=True,
            autoescape=False,
        )

    def render_text(self, source: str, origin: str = "<string>") -> str:
        """Render a template string.

        Args:
            source: Jinja2 template text.
            origin: Name used in error messages.

        Raises:
            TemplateError: If the template has a syntax error or uses an
                undefined variable.
        """
        try:
            return self._env.from_string(source).render(self._context)
        except JinjaTemplateError as exc:
            raise TemplateError(f"Failed to render template {origin}: {exc}") from exc

    def produce(self, source_path: Path, template_relative: PurePosixPath) -> bytes:
        """Return the output bytes for one template file."""
        raw = source_path.read_bytes()
        if is_rendered_template(template_relative):
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise TemplateError(f"Template {template_relative} is not UTF-8 text.") from exc
            rendered = self.render_text(_to_lf(text), origin=str(template_relative))
            return rendered.encode("utf-8")
        return _normalise_copied(raw)


def _to_lf(text: str) -> str:
    return text.replace("\r\n", "\n")


def _normalise_copied(raw: bytes) -> bytes:
    """Convert CRLF to LF in text files; leave binary files untouched."""
    if b"\x00" in raw:
        return raw
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return raw
    return _to_lf(text).encode("utf-8")
