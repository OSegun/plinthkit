"""Health-check result shapes returned by the health service and HTTP API."""

from typing import Literal

from pydantic import BaseModel


class CheckResult(BaseModel):
    """Outcome of one health check."""

    name: str
    passed: bool
    detail: str = ""


class HealthStatus(BaseModel):
    """Overall health: ``ok`` only when every check passed."""

    status: Literal["ok", "degraded"]
    app_name: str
    version: str
    environment: str
    checks: list[CheckResult]

    @property
    def healthy(self) -> bool:
        """True when every check passed."""
        return self.status == "ok"
