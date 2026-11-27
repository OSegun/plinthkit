"""Project types (modules) that can be selected with ``--type``.

Without ``--type`` every module is generated. With one or more types, only
those modules are generated, on top of the foundation every project gets
(configuration, core application, tests, deployment and documentation).
"""

from collections.abc import Iterable
from typing import Final

from plinthkit.core.exceptions import InvalidModuleError

# Canonical keys in display order, with human-readable labels.
MODULES: Final[dict[str, str]] = {
    "data-engineering": "Data engineering",
    "data-science": "Data science",
    "mlops": "MLOps",
    "streaming": "Streaming",
    "genai": "Generative AI (LLM applications)",
    "rag": "Retrieval-augmented generation (RAG)",
    "agentic": "Agentic AI",
}

ALL_MODULES: Final = tuple(MODULES)

# Modules that need the shared AI engineering core (LLM access, prompts, guardrails).
AI_MODULES: Final = frozenset({"genai", "rag", "agentic"})

_ALIASES: Final = {
    "de": "data-engineering",
    "ds": "data-science",
    "ml": "mlops",
    "llm": "genai",
    "gen-ai": "genai",
    "generative-ai": "genai",
    "agent": "agentic",
    "agents": "agentic",
    "agentic-ai": "agentic",
}


def _canonical(value: str) -> str:
    key = "-".join(value.strip().lower().replace("_", "-").split())
    return _ALIASES.get(key, key)


def parse_modules(values: Iterable[str] | None) -> tuple[str, ...]:
    """Turn ``--type`` values into canonical module keys.

    Values may be repeated (``--type rag --type agentic``) or comma-separated
    (``--type rag,agentic``). Case, spaces and underscores are ignored, and a
    few common aliases are accepted (``llm``, ``agents``, ``de``).

    Returns:
        Selected keys in canonical order without duplicates, or an empty tuple
        when nothing was selected (meaning: generate everything).

    Raises:
        InvalidModuleError: If a value is not a known project type.
    """
    selected: set[str] = set()
    unknown: list[str] = []
    for value in values or ():
        for part in value.split(","):
            if not part.strip():
                continue
            key = _canonical(part)
            if key in MODULES:
                selected.add(key)
            else:
                unknown.append(part.strip())
    if unknown:
        choices = ", ".join(ALL_MODULES)
        raise InvalidModuleError(
            f"Unknown project type: {', '.join(repr(u) for u in unknown)}. Choose from: {choices}."
        )
    return tuple(key for key in ALL_MODULES if key in selected)


def describe(selected: Iterable[str]) -> str:
    """Return a readable list of module labels."""
    return ", ".join(MODULES[key] for key in selected)
