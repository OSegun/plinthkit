"""Locate templates and translate template paths into output paths."""

from importlib.resources import files
from pathlib import Path, PurePosixPath

from plinthkit.core.constants import (
    DOTFILE_PREFIX,
    PACKAGE_PATH_TOKEN,
    TEMPLATE_SUFFIX,
    TEMPLATES_DIRNAME,
    TEMPLATES_PACKAGE,
)
from plinthkit.core.exceptions import TemplateError


def templates_root() -> Path:
    """Return the directory that holds the bundled template groups.

    The templates live inside the installed ``plinthkit`` package, so this works
    the same from a source checkout, an editable install, or a wheel installed
    with pip or ``uv tool install``.

    Raises:
        TemplateError: If the templates are missing or not on a normal file system.
    """
    resource = files(TEMPLATES_PACKAGE) / TEMPLATES_DIRNAME
    path = Path(str(resource))
    if not path.is_dir():
        raise TemplateError(
            f"Bundled templates were not found at {path}. The installation may be incomplete; "
            "reinstall plinthkit."
        )
    return path


def output_path_for(template_relative: PurePosixPath, package_name: str) -> PurePosixPath:
    """Translate a path inside a group's ``files`` folder to its output path.

    Rules, applied to each path part:

    * ``__package__`` becomes the generated package name.
    * A leading ``dot-`` becomes ``.`` (``dot-gitignore`` -> ``.gitignore``).
    * A trailing ``.j2`` on the file name is removed.

    Args:
        template_relative: Path relative to the group's ``files`` folder.
        package_name: The generated Python package name.

    Returns:
        The path of the file relative to the generated project root.
    """
    parts: list[str] = []
    for part in template_relative.parts:
        translated = part.replace(PACKAGE_PATH_TOKEN, package_name)
        if translated.startswith(DOTFILE_PREFIX):
            translated = "." + translated[len(DOTFILE_PREFIX) :]
        parts.append(translated)
    if parts and parts[-1].endswith(TEMPLATE_SUFFIX):
        parts[-1] = parts[-1][: -len(TEMPLATE_SUFFIX)]
    return PurePosixPath(*parts)


def is_rendered_template(template_relative: PurePosixPath) -> bool:
    """Return ``True`` if the file is rendered with Jinja2 rather than copied."""
    return template_relative.name.endswith(TEMPLATE_SUFFIX)
