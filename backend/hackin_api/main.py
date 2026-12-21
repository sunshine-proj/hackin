"""FastAPI application factory for the control plane."""

from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Response, status
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from hackin_api import admin, routes, terminal
from hackin_api.auth import reject_cross_origin
from hackin_api.catalog import LoadedCatalog, sync_catalog
from hackin_api.config import Settings
from hackin_api.health import (
    CHECK_TIMEOUT_SECONDS,
    HealthCheck,
    HealthReport,
    database_check,
    run_checks,
)
from hackin_api.instances import InstanceLimits
from hackin_api.logging import configure_logging
from hackin_api.provisioner import Provisioner
from hackin_api.rate_limit import RateLimiter
from hackin_api.supervisor import Supervisor
from hackin_api.terminal import RECHECK_SECONDS, OpenTerminal, engine_terminals

LOGIN_WINDOW_SECONDS = 300
LOGIN_ATTEMPTS_PER_USER = 5
LOGIN_ATTEMPTS_OVERALL = 50
SUBMISSION_WINDOW_SECONDS = 60
SUBMISSIONS_PER_USER = 10
START_WINDOW_SECONDS = 600
STARTS_PER_USER = 20


def build_app(
    checks: Mapping[str, HealthCheck],
    session_factory: sessionmaker[Session],
    limits: InstanceLimits,
    catalog: LoadedCatalog,
    open_terminal: OpenTerminal,
    provisioner: Provisioner,
) -> FastAPI:
    app = FastAPI(title="Hackin API", dependencies=[Depends(reject_cross_origin)])
    app.state.session_factory = session_factory
    app.state.limits = limits
    app.state.catalog = catalog
    app.state.provisioner = provisioner
    app.state.open_terminal = open_terminal
    app.state.terminal_recheck_seconds = RECHECK_SECONDS
    app.state.start_limit = RateLimiter(STARTS_PER_USER, START_WINDOW_SECONDS)
    app.state.submission_limit = RateLimiter(SUBMISSIONS_PER_USER, SUBMISSION_WINDOW_SECONDS)
    app.state.login_limit_per_user = RateLimiter(LOGIN_ATTEMPTS_PER_USER, LOGIN_WINDOW_SECONDS)
    app.state.login_limit_overall = RateLimiter(LOGIN_ATTEMPTS_OVERALL, LOGIN_WINDOW_SECONDS)
    app.include_router(routes.public)
    app.include_router(routes.protected)
    app.include_router(admin.router)
    app.include_router(terminal.router)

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
    provisioner = Provisioner(settings.engine_url)
    session_factory = sessionmaker(engine)
    app = build_app(
        {"database": database_check(engine), "provisioner": provisioner.check_health},
        session_factory,
        InstanceLimits(
            max_active=settings.max_instances,
            max_per_player=settings.max_instances_per_player,
            labs_port=settings.labs_port,
        ),
        LoadedCatalog(),  # Replaced at startup.
        engine_terminals(settings.engine_url),
        provisioner,
    )
    supervisor = Supervisor(session_factory, provisioner)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        with session_factory() as database:
            app.state.catalog = sync_catalog(database, settings.challenges_dir)
        supervisor.start()
        yield
        supervisor.stop()
        provisioner.close()
        engine.dispose()

    app.router.lifespan_context = lifespan
    return app
