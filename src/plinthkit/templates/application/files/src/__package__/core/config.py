"""Layered, validated configuration.

Values are resolved in this order (later wins):

1. ``configs/base.yaml``
2. ``configs/<environment>.yaml``, where the environment comes from the
   ``APP_ENVIRONMENT`` variable (or ``.env``), defaulting to ``development``
3. a local ``.env`` file
4. environment variables with the ``APP_`` prefix; nested keys use ``__``,
   for example ``APP_API__PORT=9000``

The configs folder is ``./configs`` relative to the working directory, or the
folder named by ``APP_CONFIG_DIR``. Secrets are read from environment
variables only and are never written to YAML.
"""

import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from dotenv import dotenv_values
from pydantic import BaseModel, Field, SecretStr, ValidationError, field_validator
from pydantic.fields import FieldInfo
from pydantic_settings import BaseSettings, PydanticBaseSettingsSource, SettingsConfigDict

from .constants import (
    APP_NAME,
    BASE_CONFIG_FILE,
    CONFIG_DIR_ENV_VAR,
    DEFAULT_CONFIG_DIR,
    DEFAULT_ENVIRONMENT,
    DEFAULT_RANDOM_SEED,
    DOTENV_FILE,
    ENV_PREFIX,
    ENVIRONMENT_ENV_VAR,
    MODEL_CONFIG_FILE,
    SUPPORTED_ENVIRONMENTS,
)
from .exceptions import ConfigurationError

Environment = Literal["development", "staging", "production"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


def config_dir() -> Path:
    """Return the folder holding the YAML configuration files."""
    return Path(os.environ.get(CONFIG_DIR_ENV_VAR, DEFAULT_CONFIG_DIR))


def selected_environment() -> str:
    """Return the environment name from the process environment or ``.env``.

    Raises:
        ConfigurationError: If the name is not a supported environment.
    """
    value = os.environ.get(ENVIRONMENT_ENV_VAR)
    if value is None and Path(DOTENV_FILE).is_file():
        value = dotenv_values(DOTENV_FILE).get(ENVIRONMENT_ENV_VAR)
    environment = (value or DEFAULT_ENVIRONMENT).strip().lower()
    if environment not in SUPPORTED_ENVIRONMENTS:
        supported = ", ".join(SUPPORTED_ENVIRONMENTS)
        raise ConfigurationError(
            f"{ENVIRONMENT_ENV_VAR}={environment!r} is not supported. Use one of: {supported}."
        )
    return environment


def read_yaml(path: Path, *, required: bool = False) -> dict[str, Any]:
    """Read a YAML mapping from ``path``.

    Returns an empty dict for a missing optional file.

    Raises:
        ConfigurationError: If a required file is missing, the YAML is invalid,
            or the top level is not a mapping.
    """
    if not path.is_file():
        if required:
            raise ConfigurationError(
                f"Configuration file not found: {path}. Run from the project root or set "
                f"{CONFIG_DIR_ENV_VAR}."
            )
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        raise ConfigurationError(f"Invalid YAML in {path}: {exc}") from exc
    if data is None:
        return {}
    if not isinstance(data, dict):
        raise ConfigurationError(f"{path} must contain a mapping at the top level.")
    return data


def deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Return a new dict with ``override`` merged into ``base`` recursively."""
    merged = dict(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = deep_merge(merged[key], value)
        else:
            merged[key] = value
    return merged


def load_yaml_config(directory: Path | None = None, environment: str | None = None) -> dict:
    """Merge ``base.yaml`` with the environment file and return the result."""
    folder = directory or config_dir()
    env = environment or selected_environment()
    base = read_yaml(folder / BASE_CONFIG_FILE, required=True)
    return deep_merge(base, read_yaml(folder / f"{env}.yaml"))


class YamlConfigSource(PydanticBaseSettingsSource):
    """Settings source that supplies values from the layered YAML files."""

    def get_field_value(self, field: FieldInfo, field_name: str) -> tuple[Any, str, bool]:
        # Values are provided all at once by __call__.
        return None, field_name, False

    def __call__(self) -> dict[str, Any]:
        return load_yaml_config()


class PathsSettings(BaseModel):
    """Project folders, relative to the working directory unless absolute."""

    data_dir: Path = Path("data")
    models_dir: Path = Path("models")
    prompts_dir: Path = Path("prompts")
    knowledge_base_dir: Path = Path("knowledge_base")


class ApiSettings(BaseModel):
    """HTTP server settings."""

    host: str = "127.0.0.1"
    port: int = Field(default=8000, ge=0, le=65535)


class Settings(BaseSettings):
    """Application settings. Create with :func:`load_settings`."""

    model_config = SettingsConfigDict(
        env_prefix=ENV_PREFIX,
        env_nested_delimiter="__",
        env_file=DOTENV_FILE,
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
    )

    app_name: str = APP_NAME
    environment: Environment = "development"
    debug: bool = False
    log_level: LogLevel = "INFO"
    log_format: Literal["text", "json"] = "text"
    logging_config: str = "logging.yaml"
    paths: PathsSettings = Field(default_factory=PathsSettings)
    api: ApiSettings = Field(default_factory=ApiSettings)

    # Secrets: environment variables only (APP_DATABASE_URL, APP_LLM_API_KEY).
    database_url: SecretStr | None = None
    llm_api_key: SecretStr | None = None

    @field_validator("log_level", mode="before")
    @classmethod
    def _upper_log_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        # Earlier sources take priority: explicit arguments, then environment
        # variables, then .env, then YAML files.
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            YamlConfigSource(settings_cls),
            file_secret_settings,
        )


def load_settings(**overrides: Any) -> Settings:
    """Load and validate settings.

    Raises:
        ConfigurationError: If any value is missing or invalid.
    """
    try:
        return Settings(**overrides)
    except ValidationError as exc:
        raise ConfigurationError(f"Invalid configuration:\n{exc}") from exc


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return settings loaded once per process. Call ``get_settings.cache_clear()`` to reload."""
    return load_settings()


class TrainingConfig(BaseModel):
    """Data split settings."""

    test_size: float = Field(default=0.2, gt=0, lt=1)
    validation_size: float = Field(default=0.1, ge=0, lt=1)


class EvaluationConfig(BaseModel):
    """Evaluation targets."""

    primary_metric: str = "f1"
    min_primary_metric: float = Field(default=0.7, ge=0)


class ModelConfig(BaseModel):
    """Contents of ``configs/model.yaml``."""

    name: str
    version: str
    task: Literal["classification", "regression", "ranking", "generation"]
    random_seed: int = DEFAULT_RANDOM_SEED
    target_column: str | None = None
    features: list[str] = Field(default_factory=list)
    training: TrainingConfig = Field(default_factory=TrainingConfig)
    hyperparameters: dict[str, Any] = Field(default_factory=dict)
    evaluation: EvaluationConfig = Field(default_factory=EvaluationConfig)


def load_model_config(directory: Path | None = None) -> ModelConfig:
    """Load and validate ``configs/model.yaml``.

    Raises:
        ConfigurationError: If the file is missing or invalid.
    """
    path = (directory or config_dir()) / MODEL_CONFIG_FILE
    try:
        return ModelConfig.model_validate(read_yaml(path, required=True))
    except ValidationError as exc:
        raise ConfigurationError(f"Invalid model configuration in {path}:\n{exc}") from exc
