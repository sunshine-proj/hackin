"""Allowlist policy for challenge Compose files.

Only the keys modelled here are accepted. The provisioning service builds
containers from these models, so a setting that is not modelled cannot reach
Docker. It also applies the baseline itself: an isolated network, no
capabilities, no-new-privileges, and no published ports.

Storage is limited by requiring a read-only root filesystem, so that a service can
only write to tmpfs mounts, which have a size and count towards its memory limit.
"""

import re
from pathlib import Path
from typing import Annotated, Any, Literal, Self

from pydantic import Field, StringConstraints, field_validator, model_validator

from hackin_challenges.manifest import Slug, StrictModel

MIB = 1024**2
MAX_MEMORY_BYTES = 1024 * MIB
MAX_TMPFS_BYTES = 512 * MIB
MAX_CHALLENGE_MEMORY_BYTES = 1024 * MIB
MAX_CHALLENGE_CPUS = 2.0

Size = Annotated[str, StringConstraints(pattern=r"^[1-9][0-9]{0,9}[kmg]$")]
Duration = Annotated[str, StringConstraints(pattern=r"^[1-9][0-9]{0,3}(ms|s|m)$")]
# Numeric and not root, because a name can only be checked by inspecting the image.
User = Annotated[str, StringConstraints(pattern=r"^[1-9][0-9]{0,8}:[1-9][0-9]{0,8}$")]
EnvironmentName = Annotated[str, StringConstraints(pattern=r"^[A-Za-z_][A-Za-z0-9_]*$")]
Command = str | list[str]

IMAGE = re.compile(
    r"^[a-z0-9][a-z0-9._/:-]*?"
    r"(:(?P<tag>[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}))?"
    r"(@sha256:[0-9a-f]{64})?$"
)
TMPFS = re.compile(r"^/[A-Za-z0-9._/-]+:(?P<options>[a-z0-9=,]+)$")


def parse_size(value: str) -> int:
    return int(value[:-1]) * {"k": 1024, "m": MIB, "g": 1024 * MIB}[value[-1]]


def check_pinned_image(image: str) -> str:
    match = IMAGE.fullmatch(image)
    if match is None:
        raise ValueError(f"invalid image name: {image}")
    if "@sha256:" not in image and match["tag"] in (None, "latest"):
        raise ValueError(f"image must be pinned to a version tag or digest: {image}")
    return image


class Healthcheck(StrictModel):
    test: Annotated[list[str], Field(min_length=2)]
    interval: Duration
    timeout: Duration
    retries: Annotated[int, Field(ge=1, le=60)]
    start_period: Duration | None = None

    @field_validator("test")
    @classmethod
    def check_test(cls, test: list[str]) -> list[str]:
        if test[0] not in ("CMD", "CMD-SHELL"):
            raise ValueError("test must start with CMD or CMD-SHELL")
        return test


class ComposeService(StrictModel):
    image: str | None = None
    build: str | None = None
    command: Command | None = None
    entrypoint: Command | None = None
    working_dir: Annotated[str, StringConstraints(pattern=r"^/")] | None = None
    environment: dict[EnvironmentName, str | int] = Field(default_factory=dict)
    depends_on: list[Slug] = Field(default_factory=list)
    user: User
    read_only: Literal[True]
    tmpfs: list[str] = Field(default_factory=list, max_length=8)
    mem_limit: Size
    cpus: Annotated[float, Field(gt=0, le=1)]
    pids_limit: Annotated[int, Field(ge=1, le=256)]
    healthcheck: Healthcheck

    @field_validator("mem_limit")
    @classmethod
    def check_memory(cls, value: str) -> str:
        if parse_size(value) > MAX_MEMORY_BYTES:
            raise ValueError("mem_limit must be at most 1g")
        return value

    @field_validator("tmpfs")
    @classmethod
    def check_tmpfs(cls, mounts: list[str]) -> list[str]:
        for mount in mounts:
            match = TMPFS.fullmatch(mount)
            if match is None or ".." in mount:
                raise ValueError(f"tmpfs must look like /path:size=64m, not {mount}")
            options = [option.partition("=") for option in match["options"].split(",")]
            names = [name for name, _, _ in options]
            if len(set(names)) != len(names) or not set(names) <= {"size", "uid", "gid", "mode"}:
                raise ValueError(f"tmpfs allows size, uid, gid, and mode, once each: {mount}")
            size = next((value for name, _, value in options if name == "size"), "")
            if not re.fullmatch(r"[1-9][0-9]{0,9}[kmg]", size):
                raise ValueError(f"tmpfs needs a size such as size=64m: {mount}")
            if parse_size(size) > MAX_TMPFS_BYTES:
                raise ValueError(f"tmpfs size must be at most 512m: {mount}")
        return mounts

    @model_validator(mode="after")
    def check_source(self) -> Self:
        if (self.image is None) == (self.build is None):
            raise ValueError("set either image or build, not both")
        if self.image is not None:
            check_pinned_image(self.image)
        return self


class ComposeFile(StrictModel):
    services: Annotated[dict[Slug, ComposeService], Field(min_length=1, max_length=6)]

    @model_validator(mode="after")
    def check_dependencies(self) -> Self:
        for name, service in self.services.items():
            unknown = sorted(set(service.depends_on) - set(self.services))
            if unknown:
                raise ValueError(f"{name} depends on unknown services: {', '.join(unknown)}")
        self.start_order()
        if (
            sum(parse_size(s.mem_limit) for s in self.services.values())
            > MAX_CHALLENGE_MEMORY_BYTES
        ):
            raise ValueError("the services' mem_limit may add up to at most 1g")
        if sum(service.cpus for service in self.services.values()) > MAX_CHALLENGE_CPUS:
            raise ValueError("the services' cpus may add up to at most 2")
        return self

    def start_order(self) -> list[list[str]]:
        """Group services so that each group only depends on earlier groups."""
        remaining = {name: set(service.depends_on) for name, service in self.services.items()}
        groups = []
        while remaining:
            ready = {name for name, dependencies in remaining.items() if not dependencies}
            if not ready:
                raise ValueError("depends_on contains a cycle")
            groups.append(sorted(ready))
            remaining = {n: deps - ready for n, deps in remaining.items() if n not in ready}
        return groups


def check_no_interpolation(value: Any) -> None:  # noqa: ANN401 - walks arbitrary YAML
    """Reject "$", which Compose would expand using the operator's environment."""
    if isinstance(value, dict):
        for key, item in value.items():
            check_no_interpolation(key)
            check_no_interpolation(item)
    elif isinstance(value, list):
        for item in value:
            check_no_interpolation(item)
    elif isinstance(value, str) and "$" in value:
        raise ValueError('"$" is not allowed; put shell logic in a script inside the image')


def check_build_contexts(compose: ComposeFile, directory: Path) -> None:
    """Require every build context to be inside the challenge, with pinned base images."""
    root = directory.resolve()
    for name, service in compose.services.items():
        if service.build is None:
            continue
        context = (root / service.build).resolve()
        if context == root or not context.is_relative_to(root):
            raise ValueError(f"{name}: build must be a subdirectory of the challenge")
        if not context.is_dir():
            raise ValueError(f"{name}: build directory {service.build} does not exist")
        for path in context.rglob("*"):
            if path.is_symlink():
                raise ValueError(f"{name}: symbolic links are not allowed in a build directory")
        dockerfile = context / "Dockerfile"
        if not dockerfile.is_file():
            raise ValueError(f"{name}: {service.build}/Dockerfile does not exist")
        check_base_images(name, dockerfile.read_text(encoding="utf-8"))


def check_base_images(name: str, dockerfile: str) -> None:
    stages: set[str] = set()
    for line in dockerfile.splitlines():
        words = line.split()
        if not words or words[0].upper() != "FROM":
            continue
        words = [word for word in words[1:] if not word.startswith("--")]
        if not words:
            raise ValueError(f"{name}: FROM needs an image on the same line")
        if words[0].lower() not in stages and words[0] != "scratch":
            try:
                check_pinned_image(words[0])
            except ValueError as error:
                raise ValueError(f"{name}: {error}") from None
        if len(words) == 3 and words[1].upper() == "AS":
            stages.add(words[2].lower())
