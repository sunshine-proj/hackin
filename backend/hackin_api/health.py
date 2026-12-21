"""Health checks for the API and the services it depends on."""

from collections.abc import Callable, Mapping
from typing import Literal

import httpx
import structlog
from pydantic import BaseModel
from sqlalchemy import Engine, text

CHECK_TIMEOUT_SECONDS = 2

HealthCheck = Callable[[], None]
Status = Literal["ok", "unavailable"]

log = structlog.get_logger(__name__)


class HealthReport(BaseModel):
    status: Status
    components: dict[str, Status]


def database_check(engine: Engine) -> HealthCheck:
    def check() -> None:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    return check


def provisioner_check(client: httpx.Client) -> HealthCheck:
    def check() -> None:
        client.get("/health", timeout=CHECK_TIMEOUT_SECONDS).raise_for_status()

    return check


def run_checks(checks: Mapping[str, HealthCheck]) -> HealthReport:
    """Run every check. A check fails by raising; details are only logged."""
    components: dict[str, Status] = {}
    for name, check in checks.items():
        try:
            check()
            components[name] = "ok"
        except Exception as error:
            log.warning("health_check_failed", component=name, error_type=type(error).__name__)
            components[name] = "unavailable"
    healthy = all(status == "ok" for status in components.values())
    return HealthReport(status="ok" if healthy else "unavailable", components=components)
