"""The one interactive question plinthkit asks: the project name."""

from collections.abc import Callable

from rich.console import Console
from rich.prompt import Prompt

from plinthkit.core.exceptions import InvalidProjectNameError
from plinthkit.utils.console import print_error
from plinthkit.utils.naming import ProjectNames

PROMPT_TEXT = "Enter your project name"
MAX_ATTEMPTS = 3


def ask_project_name(
    console: Console,
    validate: Callable[[str], ProjectNames],
    attempts: int = MAX_ATTEMPTS,
) -> ProjectNames:
    """Ask for the project name until a valid one is given.

    Args:
        console: Console used for the prompt and error messages.
        validate: Function turning raw text into :class:`ProjectNames`.
        attempts: How many invalid answers are allowed before giving up.

    Returns:
        The validated names.

    Raises:
        InvalidProjectNameError: If every attempt is invalid.
        EOFError: If input ends (for example, stdin is closed).
    """
    for _ in range(attempts):
        raw = Prompt.ask(PROMPT_TEXT, console=console)
        try:
            return validate(raw)
        except InvalidProjectNameError as exc:
            print_error(console, str(exc))
    raise InvalidProjectNameError(f"No valid project name was given after {attempts} attempts.")
