"""Template group manifest validation."""

import pytest
from pydantic import ValidationError

from plinthkit.core.config import TemplateGroupManifest


def test_valid_manifest() -> None:
    manifest = TemplateGroupManifest.model_validate(
        {
            "label": "Step",
            "order": 1,
            "directories": ["data/raw"],
            "packages": {"core/settings": "Settings"},
        }
    )
    assert manifest.directories == ("data/raw",)
    assert manifest.packages == {"core/settings": "Settings"}


@pytest.mark.parametrize(
    "data",
    [
        {"label": "", "order": 1},
        {"label": "x", "order": -1},
        {"label": "x", "order": 1, "unknown": True},
        {"label": "x", "order": 1, "directories": ["/etc"]},
        {"label": "x", "order": 1, "directories": ["../outside"]},
        {"label": "x", "order": 1, "directories": ["data\\raw"]},
        {"label": "x", "order": 1, "directories": ["a", "a"]},
        {"label": "x", "order": 1, "packages": {"not-an-identifier": "x"}},
        {"label": "x", "order": 1, "packages": {"core": "   "}},
    ],
)
def test_invalid_manifests_are_rejected(data: dict) -> None:
    with pytest.raises(ValidationError):
        TemplateGroupManifest.model_validate(data)
