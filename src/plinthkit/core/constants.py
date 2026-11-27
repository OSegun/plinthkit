"""Fixed values used across plinthkit.

Keeping them in one place means a rule (for example the longest allowed
project name) is defined once and every module reads the same value.
"""

from typing import Final

APP_NAME: Final = "plinthkit"
BANNER_TITLE: Final = "PLINTHKIT  -  PROJECT SCAFFOLDER"

# Template layout -----------------------------------------------------------
# Templates ship inside the package (``plinthkit/templates``) so they are
# always present in the wheel and resolvable after installation.
TEMPLATES_PACKAGE: Final = "plinthkit"
TEMPLATES_DIRNAME: Final = "templates"
MANIFEST_FILENAME: Final = "manifest.yaml"
FILES_DIRNAME: Final = "files"

# A file whose name ends in ``.j2`` is rendered with Jinja2 and the suffix is
# removed. Any other file is copied byte for byte.
TEMPLATE_SUFFIX: Final = ".j2"

# Path tokens. ``__package__`` in a template path becomes the generated
# Python package name. A path part starting with ``dot-`` becomes a dotfile,
# so templates never contain hidden files that packaging tools might skip.
PACKAGE_PATH_TOKEN: Final = "__package__"
DOTFILE_PREFIX: Final = "dot-"

# Placeholder file that keeps otherwise empty directories in version control.
KEEP_FILENAME: Final = ".gitkeep"

# Project name rules ---------------------------------------------------------
# 50 keeps derived names such as "<name>-config" within Kubernetes' 63-character
# limit for names and label values.
MAX_NAME_LENGTH: Final = 50
ALLOWED_NAME_PATTERN: Final = r"^[A-Za-z0-9 _.\-]+$"

# Names that would break imports, tooling or Windows file handling.
RESERVED_PACKAGE_NAMES: Final = frozenset({"src", "tests", "test", "site", "plinthkit"})
WINDOWS_RESERVED_NAMES: Final = frozenset(
    {"con", "prn", "aux", "nul"}
    | {f"com{i}" for i in range(1, 10)}
    | {f"lpt{i}" for i in range(1, 10)}
)

# Environment variables ------------------------------------------------------
LOG_LEVEL_ENV_VAR: Final = "PLINTHKIT_LOG_LEVEL"
# Reproducible-builds convention: when set, the generated copyright year is
# taken from this Unix timestamp instead of today's date.
SOURCE_DATE_EPOCH_ENV_VAR: Final = "SOURCE_DATE_EPOCH"

# Generated project defaults -------------------------------------------------
GENERATED_MIN_PYTHON: Final = "3.11"
GENERATED_DOCKER_PYTHON: Final = "3.12"
GENERATED_ENV_PREFIX: Final = "APP_"
GENERATED_VERSION: Final = "0.1.0"
