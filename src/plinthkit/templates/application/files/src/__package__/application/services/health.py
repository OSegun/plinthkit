"""Health checks used by the CLI, the HTTP server and scripts/health_check.py."""

from pathlib import Path

from ... import __version__
from ...core.config import Settings
from ...domain.schemas.health import CheckResult, HealthStatus


def _directory_check(name: str, path: Path) -> CheckResult:
    if path.is_dir():
        return CheckResult(name=name, passed=True, detail=str(path))
    return CheckResult(name=name, passed=False, detail=f"missing directory: {path}")


def check_health(settings: Settings) -> HealthStatus:
    """Run every health check and summarise the result.

    Checks that configuration loaded and that the data and model folders exist.
    Add checks here (database reachable, model file present) as the project grows.
    """
    checks = [
        CheckResult(name="configuration", passed=True, detail=settings.environment),
        _directory_check("data_directory", settings.paths.data_dir),
        _directory_check("models_directory", settings.paths.models_dir),
    ]
    status = "ok" if all(check.passed for check in checks) else "degraded"
    return HealthStatus(
        status=status,
        app_name=settings.app_name,
        version=__version__,
        environment=settings.environment,
        checks=checks,
    )
