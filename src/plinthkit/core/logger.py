"""Diagnostic logging for plinthkit.

User-facing output goes through Rich (see ``plinthkit.utils.console``).
This logger is for troubleshooting: it is silent by default and can be
switched on with ``PLINTHKIT_LOG_LEVEL=DEBUG``.
"""

import logging
import os

from plinthkit.core.constants import APP_NAME, LOG_LEVEL_ENV_VAR

_DEFAULT_LEVEL = "WARNING"


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a logger in the ``plinthkit`` namespace."""
    return logging.getLogger(f"{APP_NAME}.{name}" if name else APP_NAME)


def configure_logging(level: str | None = None) -> None:
    """Attach a stderr handler to the ``plinthkit`` logger.

    Args:
        level: Log level name. Falls back to ``PLINTHKIT_LOG_LEVEL`` and then
            to ``WARNING``. Unknown names fall back to ``WARNING``.
    """
    chosen = (level or os.environ.get(LOG_LEVEL_ENV_VAR) or _DEFAULT_LEVEL).upper()
    numeric = logging.getLevelName(chosen)
    if not isinstance(numeric, int):
        numeric = logging.WARNING

    logger = get_logger()
    logger.setLevel(numeric)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        logger.addHandler(handler)
    logger.propagate = False
