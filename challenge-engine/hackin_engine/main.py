"""Internal API of the provisioning service.

Only the control plane API may reach this service. Every operation added here
must accept known challenge IDs and validated parameters, never Compose YAML,
image names, mounts, Docker arguments, or commands.
"""

from typing import Literal

from fastapi import FastAPI
from pydantic_settings import BaseSettings, SettingsConfigDict

from hackin_engine.logging import configure_logging


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="HACKIN_")

    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


def build_app() -> FastAPI:
    # The interactive docs are disabled to keep the internal surface minimal.
    app = FastAPI(title="Hackin provisioning service", docs_url=None, redoc_url=None)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


def create_app() -> FastAPI:
    """Build the production app from environment settings."""
    configure_logging(Settings().log_level)
    return build_app()
