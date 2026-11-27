"""Application exception hierarchy.

Catch :class:`AppError` at the edges (CLI, API) to turn expected failures into
clear messages, and let unexpected exceptions surface with a traceback.
"""


class AppError(Exception):
    """Base class for expected application errors."""


class ConfigurationError(AppError):
    """Configuration files or environment variables are missing or invalid."""


class DataValidationError(AppError):
    """Input data does not match the expected schema or quality rules."""


class PipelineError(AppError):
    """A pipeline step failed."""


class ModelError(AppError):
    """Model training, loading or inference failed."""


class ExternalServiceError(AppError):
    """A call to an external service (API, database, broker) failed."""
