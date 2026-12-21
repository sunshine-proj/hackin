"""Internal API of the provisioning service.

Only the control plane API may reach this service. Every operation accepts known
challenge IDs and generated instance IDs, never Compose YAML, image names, mounts,
Docker arguments, or commands.
"""

import asyncio
from collections import Counter
from typing import Annotated

import docker
import structlog
from docker.errors import DockerException
from fastapi import FastAPI, HTTPException, Path, WebSocket, WebSocketDisconnect, status
from pydantic import BaseModel

from hackin_challenges import load_challenges
from hackin_engine.config import Settings
from hackin_engine.errors import ProvisionError
from hackin_engine.logging import configure_logging
from hackin_engine.provisioner import Provisioner
from hackin_engine.routes import RouteStore
from hackin_engine.terminal import TerminalError, relay

# Older versions lack the isolated gateway mode, without which labs could reach the host.
MINIMUM_DOCKER_VERSION = 28
DOCKER_TIMEOUT_SECONDS = 600
TERMINALS_PER_INSTANCE = 3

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

    @app.post("/instances/{instance_id}/checks/{objective_id}")
    def run_check(instance_id: InstanceId, objective_id: str) -> bool:
        """Return whether the lab meets an objective, using the challenge's own check."""
        try:
            return provisioner.run_check(instance_id, objective_id)
        except ProvisionError as error:
            raise HTTPException(status.HTTP_409_CONFLICT, error.code) from None

    @app.get("/instances/{instance_id}/logs")
    def read_logs(instance_id: InstanceId) -> dict[str, str]:
        """Return the last output of each service."""
        return provisioner.read_logs(instance_id)

    @app.post("/reconcile")
    def reconcile() -> dict[str, bool]:
        """Repair what can be repaired, and return which instances exist and still work."""
        return provisioner.reconcile()

    open_terminals: Counter[str] = Counter()

    @app.websocket("/instances/{instance_id}/terminal")
    async def terminal(websocket: WebSocket, instance_id: InstanceId) -> None:
        """Connect to the command that the instance's challenge offers as a terminal."""
        if open_terminals[instance_id] >= TERMINALS_PER_INSTANCE:
            await websocket.close(status.WS_1013_TRY_AGAIN_LATER)
            return
        open_terminals[instance_id] += 1
        try:
            session = await asyncio.to_thread(provisioner.open_terminal, instance_id)
            try:
                await websocket.accept()
                await relay(websocket, session)
            finally:
                # Handed to a thread at once and shielded, so that neither cancelling this
                # request nor shutting down can leave a shell behind.
                loop = asyncio.get_running_loop()
                await asyncio.shield(loop.run_in_executor(None, session.close))
        except TerminalError as error:
            log.warning("terminal_failed", instance=instance_id, error=str(error))
        finally:
            open_terminals[instance_id] -= 1
            if not open_terminals[instance_id]:
                del open_terminals[instance_id]
        try:
            await websocket.close()
        except (RuntimeError, WebSocketDisconnect):
            pass  # The other side has already closed the connection.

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
