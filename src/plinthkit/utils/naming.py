"""Turn a user-supplied project name into safe, consistent names.

One input produces three outputs:

* a directory name (``customer-intelligence-platform``)
* a Python package name (``customer_intelligence_platform``)
* a display name (``Customer Intelligence Platform``)

Invalid input is rejected with a message that says what to change, rather
than being silently rewritten into something the user did not expect.
"""

import keyword
import re
import sys

from pydantic import BaseModel, ConfigDict

from plinthkit.core.constants import (
    ALLOWED_NAME_PATTERN,
    MAX_NAME_LENGTH,
    RESERVED_PACKAGE_NAMES,
    WINDOWS_RESERVED_NAMES,
)
from plinthkit.core.exceptions import InvalidProjectNameError

_SEPARATORS = re.compile(r"[ _.\-]+")
_ALLOWED = re.compile(ALLOWED_NAME_PATTERN)

# Import names the generated project depends on. A package with one of these
# names would shadow the real library and break the generated code.
_GENERATED_DEPENDENCY_IMPORTS = frozenset(
    {"pydantic", "pydantic_settings", "yaml", "pytest", "dotenv", "typing_extensions"}
)


class ProjectNames(BaseModel):
    """The normalised forms of one project name."""

    model_config = ConfigDict(frozen=True)

    raw: str
    directory_name: str
    package_name: str
    display_name: str


def _display_word(token: str) -> str:
    """Capitalise a word for display while keeping acronyms such as ``RAG``."""
    if token.islower():
        return token.capitalize()
    return token[0].upper() + token[1:]


def normalize_project_name(raw: str) -> ProjectNames:
    """Validate ``raw`` and derive directory, package and display names.

    Args:
        raw: The name as typed by the user.

    Returns:
        The validated set of names.

    Raises:
        InvalidProjectNameError: If the name is empty, too long, contains
            unsupported characters, does not start with a letter, or would
            clash with Python keywords, the standard library or reserved names.
    """
    if not isinstance(raw, str):
        raise InvalidProjectNameError("Project name must be text.")

    stripped = raw.strip()
    if not stripped:
        raise InvalidProjectNameError("Project name cannot be empty.")
    if len(stripped) > MAX_NAME_LENGTH:
        raise InvalidProjectNameError(
            f"Project name is {len(stripped)} characters long; the maximum is {MAX_NAME_LENGTH}."
        )
    if not _ALLOWED.match(stripped):
        bad = sorted({ch for ch in stripped if not _ALLOWED.match(ch)})
        shown = " ".join(repr(ch) for ch in bad)
        raise InvalidProjectNameError(
            f"Project name contains unsupported characters: {shown}. "
            "Use letters, digits, spaces, hyphens, underscores or dots."
        )

    tokens = [token for token in _SEPARATORS.split(stripped) if token]
    if not tokens:
        raise InvalidProjectNameError("Project name must contain letters or digits.")

    directory_name = "-".join(token.lower() for token in tokens)
    if not directory_name[0].isalpha():
        raise InvalidProjectNameError(
            "Project name must start with a letter, because Python package names cannot "
            "start with a digit."
        )

    package_name = directory_name.replace("-", "_")
    _reject_reserved(package_name, directory_name)

    display_name = " ".join(_display_word(token) for token in tokens)
    return ProjectNames(
        raw=raw,
        directory_name=directory_name,
        package_name=package_name,
        display_name=display_name,
    )


def _reject_reserved(package_name: str, directory_name: str) -> None:
    """Raise if the derived names clash with Python, tooling or Windows."""
    if not package_name.isidentifier():  # defensive: the character rules should prevent this
        raise InvalidProjectNameError(f"{package_name!r} is not a valid Python package name.")
    if keyword.iskeyword(package_name) or keyword.issoftkeyword(package_name):
        raise InvalidProjectNameError(f"{package_name!r} is a Python keyword.")
    if package_name in sys.stdlib_module_names:
        raise InvalidProjectNameError(
            f"{package_name!r} is a Python standard-library module; importing it would be "
            "ambiguous. Choose a more specific name."
        )
    if package_name in RESERVED_PACKAGE_NAMES or package_name in _GENERATED_DEPENDENCY_IMPORTS:
        raise InvalidProjectNameError(
            f"{package_name!r} is reserved because it clashes with project folders or "
            "dependencies. Choose a more specific name."
        )
    if directory_name in WINDOWS_RESERVED_NAMES or package_name in WINDOWS_RESERVED_NAMES:
        raise InvalidProjectNameError(f"{directory_name!r} is a reserved device name on Windows.")
