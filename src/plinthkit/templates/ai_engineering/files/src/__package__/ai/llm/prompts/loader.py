"""Load prompt templates from the ``prompts/`` folder and fill in values.

Prompts live in files, not in code, so they can be reviewed, versioned and
evaluated like any other artefact. Templates use ``$name`` placeholders
(Python's ``string.Template``), which do not clash with JSON braces.
"""

from pathlib import Path
from string import Template


def load_prompt(name: str, directory: Path) -> str:
    """Return the text of ``<directory>/<name>.md``.

    Raises:
        FileNotFoundError: If the prompt file does not exist.
        ValueError: If ``name`` tries to leave ``directory``.
    """
    base = directory.resolve()
    path = (base / f"{name}.md").resolve()
    if base not in path.parents:
        raise ValueError(f"Prompt name {name!r} points outside {directory}.")
    if not path.is_file():
        raise FileNotFoundError(f"Prompt not found: {path}")
    return path.read_text(encoding="utf-8")


def render_prompt(template: str, **values: object) -> str:
    """Substitute ``$placeholders`` in ``template``.

    Raises:
        ValueError: If a placeholder has no value, naming the missing one.
    """
    try:
        return Template(template).substitute({k: str(v) for k, v in values.items()})
    except KeyError as exc:
        raise ValueError(f"Missing value for prompt placeholder ${exc.args[0]}") from exc
