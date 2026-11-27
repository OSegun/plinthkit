"""Terminal output: banner, progress lines, summary and errors.

All user-facing text is produced here so the wording stays consistent and the
rest of the code does not depend on Rich directly.
"""

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from plinthkit.core.constants import BANNER_TITLE

_RULE_WIDTH = 48


def make_console() -> Console:
    """Create the console used for all output (highlighting off for plain text)."""
    return Console(highlight=False)


def _supports_unicode(console: Console) -> bool:
    return (console.encoding or "").lower().replace("-", "").startswith("utf")


def tick(console: Console) -> str:
    """Return a check mark, or ``OK`` on terminals that cannot print one."""
    return "✓" if _supports_unicode(console) else "OK"


def print_banner(console: Console) -> None:
    """Print the welcome banner."""
    rule = "=" * _RULE_WIDTH
    console.print(rule, style="bold blue")
    console.print(BANNER_TITLE.center(_RULE_WIDTH), style="bold")
    console.print(rule, style="bold blue")
    console.print()


@contextmanager
def step(console: Console, label: str) -> Iterator[None]:
    """Show a spinner while a step runs, then a ``[✓] label`` line when it succeeds."""
    with console.status(f"{label}..."):
        yield
    console.print(f"[green]\\[{tick(console)}][/green] {label}")


def print_summary(
    console: Console, *, location: Path, directory_name: str, package_name: str, files: int
) -> None:
    """Print the completion message and next steps."""
    console.print()
    console.print("[bold green]Project successfully created![/bold green]")
    console.print()
    console.print(f"Location: ./{location.name}")
    console.print(f"Files created: {files}")
    console.print()
    console.print("Next steps:")
    console.print()
    for command in (
        f"cd {directory_name}",
        "uv sync",
        "uv run pytest",
        f"uv run python -m {package_name}",
    ):
        console.print(f"  {command}")
    console.print()
    console.print("Happy building!")


def print_error(console: Console, message: str) -> None:
    """Print an error in a red panel."""
    console.print(Panel(Text(message), title="Error", border_style="red", expand=False))
