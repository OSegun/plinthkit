"""Parsing of ``--type`` values into module keys."""

import pytest

from plinthkit.core.exceptions import InvalidModuleError
from plinthkit.core.modules import ALL_MODULES, MODULES, describe, parse_modules


def test_no_selection_means_everything() -> None:
    assert parse_modules(None) == ()
    assert parse_modules([]) == ()
    assert parse_modules(["", " , "]) == ()


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        (["rag"], ("rag",)),
        (["rag", "agentic"], ("rag", "agentic")),
        (["agentic,rag"], ("rag", "agentic")),
        (["RAG", " Agentic "], ("rag", "agentic")),
        (["data_engineering"], ("data-engineering",)),
        (["Data Science"], ("data-science",)),
        (["mlops", "mlops"], ("mlops",)),
        (["llm"], ("genai",)),
        (["agents"], ("agentic",)),
        (["de", "ml"], ("data-engineering", "mlops")),
        (["streaming,genai,data-science"], ("data-science", "streaming", "genai")),
    ],
)
def test_values_are_normalised_and_ordered(values: list[str], expected: tuple[str, ...]) -> None:
    assert parse_modules(values) == expected


def test_unknown_types_are_listed_with_the_choices() -> None:
    with pytest.raises(InvalidModuleError) as error:
        parse_modules(["rag", "blockchain", "web"])
    message = str(error.value)
    assert "'blockchain'" in message
    assert "'web'" in message
    for key in ALL_MODULES:
        assert key in message


def test_every_module_has_a_label() -> None:
    assert set(MODULES) == set(ALL_MODULES)
    assert describe(["rag", "agentic"]) == "Retrieval-augmented generation (RAG), Agentic AI"
