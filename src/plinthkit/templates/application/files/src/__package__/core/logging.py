"""Logging setup driven by ``configs/logging.yaml`` and settings."""

import json
import logging
import logging.config
from datetime import UTC, datetime

import yaml

from .config import Settings, config_dir


class JsonFormatter(logging.Formatter):
    """Format log records as one JSON object per line for log aggregators."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging(settings: Settings) -> None:
    """Apply the logging configuration file, then the level and format from settings."""
    path = config_dir() / settings.logging_config
    if path.is_file():
        logging.config.dictConfig(yaml.safe_load(path.read_text(encoding="utf-8")))
    else:
        logging.basicConfig()

    root = logging.getLogger()
    root.setLevel(settings.log_level)
    if settings.log_format == "json":
        for handler in root.handlers:
            handler.setFormatter(JsonFormatter())
