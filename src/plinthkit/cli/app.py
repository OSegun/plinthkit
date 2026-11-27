"""Typer application: the ``plinthkit`` command.

Usage::

    plinthkit                 # asks for the project name
    plinthkit my-project      # same, without the prompt (useful in scripts)
    plinthkit --version
"""

from pathlib import Path
from typing import Annotated

import typer

from plinthkit import __version__
from plinthkit.cli.commands import create_project
from plinthkit.core.logger import configure_logging
from plinthkit.utils.console import make_console

app = typer.Typer(
    name="plinthkit",
    help="Generate a production-ready data, ML and AI project from just a project name.",
    add_completion=False,
    pretty_exceptions_enable=False,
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
    code = create_project(name, console=make_console(), parent=Path.cwd())
    raise typer.Exit(code)
