"""FastAPI application factory for the control plane."""

from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Response, status
from sqlalchemy import create_engine

from hackin_api.config import Settings
from hackin_api.health import (
    CHECK_TIMEOUT_SECONDS,
    HealthCheck,
    HealthReport,
    database_check,
    provisioner_check,
    run_checks,
)
from hackin_api.logging import configure_logging


def build_app(checks: Mapping[str, HealthCheck]) -> FastAPI:
    app = FastAPI(title="Hackin API")

    @app.get("/api/health/live")
    def live() -> dict[str, str]:
        """Report that this process is serving requests."""
        return {"status": "ok"}

    @app.get(
        "/api/health",
        responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": HealthReport}},
    )
    def health(response: Response) -> HealthReport:
        """Report the health of the platform services."""
        report = run_checks(checks)
        if report.status != "ok":
            response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return report

    return app


def create_app() -> FastAPI:
    """Build the production app from environment settings."""
    settings = Settings()
    configure_logging(settings.log_level)
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": CHECK_TIMEOUT_SECONDS},
    )
    provisioner = httpx.Client(base_url=settings.engine_url)
    app = build_app(
        {"database": database_check(engine), "provisioner": provisioner_check(provisioner)}
    )

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        yield
        provisioner.close()
        engine.dispose()

    app.router.lifespan_context = lifespan
    return app
