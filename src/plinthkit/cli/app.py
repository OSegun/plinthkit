"""Typer application: the ``plinthkit`` command.

Usage::

    plinthkit                              # asks for the name; generates every module
    plinthkit my-project                   # same, without the prompt (useful in scripts)
    plinthkit my-project --type rag        # only the RAG modules (plus the foundation)
    plinthkit my-project -t rag -t agentic # several types
    plinthkit my-project -t rag,agentic    # same, comma-separated
    plinthkit --version
"""

from pathlib import Path
from typing import Annotated

import typer

from plinthkit import __version__
from plinthkit.cli.commands import create_project
from plinthkit.core.logger import configure_logging
from plinthkit.core.modules import ALL_MODULES
from plinthkit.utils.console import make_console

app = typer.Typer(
    name="plinthkit",
    help="Generate a production-ready data, ML and AI project from just a project name.",
    add_completion=False,
    pretty_exceptions_enable=False,
)

TYPE_HELP = (
    "Project type to generate. Repeat the option or separate types with commas. "
    f"Choices: {', '.join(ALL_MODULES)}. Without it, every module is generated."
)


def _show_version(value: bool) -> None:
    if value:
        typer.echo(f"plinthkit {__version__}")
        raise typer.Exit()


@app.command()
def main(
    name: Annotated[
        str | None,
        typer.Argument(
            help="Project name. If omitted, plinthkit asks for it.",
            show_default=False,
        ),
    ] = None,
    types: Annotated[
        list[str] | None,
        typer.Option(
            "--type",
            "-t",
            help=TYPE_HELP,
            show_default=False,
            metavar="TYPE",
        ),
    ] = None,
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            help="Show the version and exit.",
            callback=_show_version,
            is_eager=True,
        ),
    ] = False,
) -> None:
    """Create a new project in the current directory."""
    configure_logging()
    code = create_project(name, console=make_console(), parent=Path.cwd(), types=types)
    raise typer.Exit(code)
