"""Exception types raised by plinthkit.

Every expected failure derives from :class:`PlinthkitError`, so the CLI can
catch one type, show a clear message and exit with a non-zero code, while
unexpected bugs still surface with a full traceback.
"""


class PlinthkitError(Exception):
    """Base class for all expected plinthkit failures."""


class InvalidProjectNameError(PlinthkitError):
    """The project name cannot be turned into a safe directory and package name."""


class InvalidModuleError(PlinthkitError):
    """A ``--type`` value is not a known project type."""


class TargetExistsError(PlinthkitError):
    """The destination directory already exists and must not be overwritten."""


class TemplateError(PlinthkitError):
    """Templates are missing, malformed, or fail to render."""


class GenerationError(PlinthkitError):
    """Writing the generated project to disk failed."""


class OutputValidationError(GenerationError):
    """A generated file failed a consistency check (for example invalid YAML)."""
