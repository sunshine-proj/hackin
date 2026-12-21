"""Internal API of the provisioning service.

Only the control plane API may reach this service. Every operation accepts known
challenge IDs and generated instance IDs, never Compose YAML, image names, mounts,
Docker arguments, or commands.
"""

from typing import Annotated

import docker
import structlog
from docker.errors import DockerException
from fastapi import FastAPI, HTTPException, Path, status
from pydantic import BaseModel

from hackin_challenges import load_challenges
from hackin_engine.config import Settings
from hackin_engine.errors import ProvisionError
from hackin_engine.logging import configure_logging
from hackin_engine.provisioner import Provisioner
from hackin_engine.routes import RouteStore

# Older versions lack the isolated gateway mode, without which labs could reach the host.
MINIMUM_DOCKER_VERSION = 28
DOCKER_TIMEOUT_SECONDS = 600

InstanceId = Annotated[str, Path(pattern=r"^[0-9a-f]{16}$")]

log = structlog.get_logger(__name__)


class StartRequest(BaseModel):
    challenge_id: str


def build_app(provisioner: Provisioner) -> FastAPI:
    # The interactive docs are disabled to keep the internal surface minimal.
    app = FastAPI(title="Hackin provisioning service", docs_url=None, redoc_url=None)

    @app.get("/health")
    def health() -> dict[str, str]:
        try:
            provisioner.ping()
        except (DockerException, OSError):
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "docker_error") from None
        return {"status": "ok"}

    @app.put("/instances/{instance_id}", status_code=status.HTTP_204_NO_CONTENT)
    def start(instance_id: InstanceId, request: StartRequest) -> None:
        """Start an instance, or replace it with a fresh one, and wait until it is ready."""
        if not provisioner.knows(request.challenge_id):
            raise HTTPException(status.HTTP_404_NOT_FOUND, "unknown_challenge")
        try:
            provisioner.start(instance_id, request.challenge_id)
        except ProvisionError as error:
            raise HTTPException(status.HTTP_409_CONFLICT, error.code) from None

    @app.delete("/instances/{instance_id}", status_code=status.HTTP_204_NO_CONTENT)
    def remove(instance_id: InstanceId) -> None:
        """Remove an instance. Succeeds if it does not exist."""
        provisioner.remove(instance_id)

    return app


def create_app() -> FastAPI:
    """Build the production app from environment settings."""
    settings = Settings()
    configure_logging(settings.log_level)
    client = docker.from_env(timeout=DOCKER_TIMEOUT_SECONDS)
    version = str(client.version()["Version"])
    if int(version.split(".")[0]) < MINIMUM_DOCKER_VERSION:
        raise RuntimeError(
            f"Docker Engine {MINIMUM_DOCKER_VERSION} or later is required, not {version}."
        )
    result = load_challenges(settings.challenges_dir)
    log.info("challenges_loaded", valid=len(result.challenges), invalid=len(result.problems))
    return build_app(
        Provisioner(
            client,
            {challenge.manifest.id: challenge for challenge in result.challenges},
            RouteStore(settings.routes_dir, settings.lab_subnet_pool),
            settings.platform,
            settings.lab_subnet_pool,
        )
    )
