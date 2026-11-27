"""Console-script entry point.

``pyproject.toml`` maps the ``plinthkit`` command to the ``app`` object below.
"""

from plinthkit.cli.app import app

__all__ = ["app"]
