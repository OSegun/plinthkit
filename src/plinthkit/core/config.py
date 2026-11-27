"""Validated configuration models.

Two kinds of configuration are validated with Pydantic:

* :class:`TemplateGroupManifest` describes one template group, read from its
  ``manifest.yaml``. Validation catches mistakes in templates (a bad path, a
  duplicate entry) before any file is written.
* :class:`TemplateContext` is the set of values injected into every template.
"""

from pathlib import PurePosixPath
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from plinthkit.core.constants import (
    GENERATED_DOCKER_PYTHON,
    GENERATED_ENV_PREFIX,
    GENERATED_MIN_PYTHON,
    GENERATED_VERSION,
)

RelativePath = Annotated[str, Field(min_length=1)]


def _check_relative(path: str) -> str:
    """Reject absolute paths, ``..`` segments and backslashes in manifest paths."""
    if "\\" in path:
        raise ValueError(f"use forward slashes in template paths: {path!r}")
    pure = PurePosixPath(path)
    if pure.is_absolute() or ".." in pure.parts or path.startswith("~"):
        raise ValueError(f"template paths must stay inside the project: {path!r}")
    return pure.as_posix()


class TemplateGroupManifest(BaseModel):
    """Contents of a template group's ``manifest.yaml``.

    Attributes:
        label: Progress message shown while the group is generated.
        order: Groups are generated in ascending order.
        directories: Project-relative directories to create. Each receives a
            ``.gitkeep`` file so it survives in version control while empty.
        packages: Python sub-packages of ``src/<package>/`` mapped to a one-line
            description. Each receives an ``__init__.py`` whose docstring is the
            description, unless the group's files already provide one.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    label: str = Field(min_length=1)
    order: int = Field(ge=0)
    directories: tuple[RelativePath, ...] = ()
    packages: dict[RelativePath, str] = Field(default_factory=dict)

    @field_validator("directories")
    @classmethod
    def _validate_directories(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        cleaned = tuple(_check_relative(item) for item in value)
        if len(set(cleaned)) != len(cleaned):
            raise ValueError("directories contains duplicates")
        return cleaned

    @field_validator("packages")
    @classmethod
    def _validate_packages(cls, value: dict[str, str]) -> dict[str, str]:
        cleaned: dict[str, str] = {}
        for path, description in value.items():
            relative = _check_relative(path)
            if not all(part.isidentifier() for part in PurePosixPath(relative).parts):
                raise ValueError(f"package path parts must be Python identifiers: {path!r}")
            if not description.strip():
                raise ValueError(f"package {path!r} needs a description")
            cleaned[relative] = description.strip()
        return cleaned


class TemplateContext(BaseModel):
    """Values available to every template as Jinja2 variables."""

    model_config = ConfigDict(frozen=True)

    project_name: str
    package_name: str
    display_name: str
    year: int
    version: str = GENERATED_VERSION
    min_python: str = GENERATED_MIN_PYTHON
    docker_python: str = GENERATED_DOCKER_PYTHON
    env_prefix: str = GENERATED_ENV_PREFIX
