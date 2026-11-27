"""The ``create`` workflow: ask for a name, generate, report.

This module holds the workflow logic so it can be tested without Typer;
``cli.app`` only wires it to the command line.
"""

from collections.abc import Sequence
from pathlib import Path

from rich.console import Console

from plinthkit.cli.prompts import ask_project_name
from plinthkit.core.exceptions import PlinthkitError
from plinthkit.core.logger import get_logger
from plinthkit.core.modules import describe, parse_modules
from plinthkit.generator.engine import ProjectGenerator
from plinthkit.utils import console as ui
from plinthkit.utils.naming import ProjectNames, normalize_project_name

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_CANCELLED = 130

_log = get_logger("cli")


def create_project(
    name: str | None,
    *,
    console: Console,
    parent: Path,
    types: Sequence[str] | None = None,
    generator: ProjectGenerator | None = None,
) -> int:
    """Run the full create workflow and return a process exit code.

    Args:
        name: Project name given on the command line, or ``None`` to prompt.
        console: Console for all output.
        parent: Directory in which the project folder is created.
        types: ``--type`` values. Empty or ``None`` generates every module.
        generator: Generator to use; defaults to one using bundled templates.

    Returns:
        ``0`` on success, ``1`` on a handled error, ``130`` if cancelled.
    """
    ui.print_banner(console)
    try:
        # Check the types first, so a typo fails before the name is asked for.
        modules = parse_modules(types)
        names = _resolve_names(name, console)
        console.print()
        console.print(f"Project: [bold]{names.directory_name}[/bold]")
        console.print(f"Package: {names.package_name}")
        console.print(f"Modules: {describe(modules) if modules else 'all (default)'}")
        console.print()

        result = (generator or ProjectGenerator()).generate(
            names, parent, step=lambda label: ui.step(console, label), modules=modules
        )
    except PlinthkitError as exc:
        console.print()
        ui.print_error(console, str(exc))
        return EXIT_ERROR
    except (KeyboardInterrupt, EOFError):
        console.print()
        console.print("Cancelled. No files were written.")
        return EXIT_CANCELLED

    _log.debug("Generated %s files in %s", result.files_created, result.target)
    ui.print_summary(
        console,
        location=result.target,
        directory_name=names.directory_name,
        package_name=names.package_name,
        files=result.files_created,
    )
    return EXIT_OK


def _resolve_names(name: str | None, console: Console) -> ProjectNames:
    if name is not None:
        return normalize_project_name(name)
    return ask_project_name(console, normalize_project_name)
