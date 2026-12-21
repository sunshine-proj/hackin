"""Pull or build lab images and check what they would add to a container."""

import hashlib
import re
from pathlib import Path
from threading import Lock

import structlog
from docker import DockerClient
from docker.errors import BuildError, DockerException, ImageNotFound
from docker.models.images import Image

from hackin_challenges import Challenge
from hackin_challenges.compose import ComposeService
from hackin_engine.errors import ProvisionError

BUILD_MEMORY_BYTES = 1024**3

log = structlog.get_logger(__name__)


class ImageStore:
    def __init__(self, client: DockerClient) -> None:
        self._client = client
        self._lock = Lock()  # Avoids building the same image twice at the same time.

    def prepare(self, challenge: Challenge, name: str) -> Image:
        """Return the local image for a service, pulling or building it if needed."""
        service = challenge.compose.services[name]
        try:
            with self._lock:
                if service.image is not None:
                    image = self._pull(service.image)
                else:
                    context = challenge.directory / str(service.build)
                    image = self._build(context, f"hackin-lab/{challenge.manifest.id}/{name}")
        except (DockerException, BuildError) as error:
            log.warning(
                "image_failed",
                challenge=challenge.manifest.id,
                service=name,
                error=str(error)[:500],
            )
            raise ProvisionError("image_unavailable") from error
        check_volumes(image, service)
        return image

    def _pull(self, reference: str) -> Image:
        try:
            return self._client.images.get(reference)
        except ImageNotFound:
            return self._client.images.pull(reference)

    def _build(self, context: Path, repository: str) -> Image:
        tag = f"{repository}:{hash_directory(context)}"
        try:
            return self._client.images.get(tag)
        except ImageNotFound:
            image, _ = self._client.images.build(
                path=str(context),
                tag=tag,
                rm=True,
                forcerm=True,
                container_limits={"memory": BUILD_MEMORY_BYTES, "memswap": BUILD_MEMORY_BYTES},
            )
            return image


def check_volumes(image: Image, service: ComposeService) -> None:
    """Refuse images whose VOLUME instructions would create writable, unlimited volumes."""
    volumes = (image.attrs.get("Config") or {}).get("Volumes") or {}
    covered = {mount.partition(":")[0].rstrip("/") for mount in service.tmpfs}
    uncovered = sorted(path for path in volumes if path.rstrip("/") not in covered)
    if uncovered:
        log.warning("image_volume_without_tmpfs", image=image.tags, paths=uncovered)
        raise ProvisionError("image_not_allowed")


def hash_directory(directory: Path) -> str:
    """Return a tag that changes with any path, permission, or content in the directory."""
    digest = hashlib.sha256()
    for path in sorted(directory.rglob("*")):
        if path.is_file():
            executable = bool(path.stat().st_mode & 0o100)
            content = hashlib.sha256(path.read_bytes()).hexdigest()
            digest.update(f"{path.relative_to(directory)}\0{executable}\0{content}\n".encode())
    return digest.hexdigest()[:32]


def parse_duration(value: str) -> int:
    """Convert a validated duration such as "5s" to nanoseconds."""
    match = re.fullmatch(r"(\d+)(ms|s|m)", value)
    if match is None:
        raise ValueError(f"invalid duration: {value}")
    return int(match[1]) * {"ms": 10**6, "s": 10**9, "m": 60 * 10**9}[match[2]]
