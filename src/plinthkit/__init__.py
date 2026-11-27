"""plinthkit: a one-question scaffolder for data, ML and AI projects."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("plinthkit")
except PackageNotFoundError:  # pragma: no cover - only when running from an unbuilt checkout
    __version__ = "0.0.0"

__all__ = ["__version__"]
