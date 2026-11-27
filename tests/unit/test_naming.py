"""Project name validation and normalisation."""

import pytest

from plinthkit.core.constants import MAX_NAME_LENGTH
from plinthkit.core.exceptions import InvalidProjectNameError
from plinthkit.utils.naming import normalize_project_name


@pytest.mark.parametrize(
    ("raw", "directory", "package", "display"),
    [
        (
            "Customer-Intelligence-Platform",
            "customer-intelligence-platform",
            "customer_intelligence_platform",
            "Customer Intelligence Platform",
        ),
        (
            "customer-intelligence-platform",
            "customer-intelligence-platform",
            "customer_intelligence_platform",
            "Customer Intelligence Platform",
        ),
        ("rag assistant", "rag-assistant", "rag_assistant", "Rag Assistant"),
        ("RAG_Assistant", "rag-assistant", "rag_assistant", "RAG Assistant"),
        ("  churn.model v2  ", "churn-model-v2", "churn_model_v2", "Churn Model V2"),
        ("a--b__c..d", "a-b-c-d", "a_b_c_d", "A B C D"),
        ("iPhone-sales", "iphone-sales", "iphone_sales", "IPhone Sales"),
        ("x", "x", "x", "X"),
    ],
)
def test_names_are_normalised(raw: str, directory: str, package: str, display: str) -> None:
    names = normalize_project_name(raw)
    assert names.directory_name == directory
    assert names.package_name == package
    assert names.display_name == display
    assert names.raw == raw


def test_package_name_is_a_valid_identifier() -> None:
    assert normalize_project_name("Data-Platform-2026").package_name.isidentifier()


def test_longest_allowed_name_is_accepted() -> None:
    name = "a" * MAX_NAME_LENGTH
    assert normalize_project_name(name).directory_name == name


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        ("", "empty"),
        ("   ", "empty"),
        ("a" * (MAX_NAME_LENGTH + 1), "maximum"),
        ("my/project", "unsupported characters"),
        ("..\\escape", "unsupported characters"),
        ("data*", "unsupported characters"),
        ("café", "unsupported characters"),
        ("---", "must contain letters or digits"),
        ("2fast", "start with a letter"),
        ("class", "keyword"),
        ("match", "keyword"),
        ("json", "standard-library"),
        ("logging", "standard-library"),
        ("tests", "reserved"),
        ("pydantic", "reserved"),
        ("plinthkit", "reserved"),
        ("con", "reserved device name"),
        ("LPT1", "reserved device name"),
    ],
)
def test_invalid_names_are_rejected_with_a_reason(raw: str, message: str) -> None:
    with pytest.raises(InvalidProjectNameError, match=message):
        normalize_project_name(raw)


def test_non_string_input_is_rejected() -> None:
    with pytest.raises(InvalidProjectNameError):
        normalize_project_name(None)  # type: ignore[arg-type]
