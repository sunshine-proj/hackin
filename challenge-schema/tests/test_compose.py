from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from conftest import EditYaml

from hackin_challenges import load_challenges


def set_web(**values: object) -> Callable[[Any], object]:
    return lambda compose: compose["services"]["web"].update(values)


def set_db(**values: object) -> Callable[[Any], object]:
    return lambda compose: compose["services"]["db"].update(values)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (set_web(privileged=True), "privileged: Extra inputs"),
        (set_web(volumes=["/var/run/docker.sock:/var/run/docker.sock"]), "volumes: Extra inputs"),
        (set_web(ports=["8080:8080"]), "ports: Extra inputs"),
        (set_web(cap_add=["SYS_ADMIN"]), "cap_add: Extra inputs"),
        (set_web(network_mode="host"), "network_mode: Extra inputs"),
        (set_web(pid="host"), "pid: Extra inputs"),
        (set_web(devices=["/dev/kmsg"]), "devices: Extra inputs"),
        (set_web(env_file=".env"), "env_file: Extra inputs"),
        (set_web(security_opt=["seccomp:unconfined"]), "security_opt: Extra inputs"),
        (lambda c: c.update(networks={"x": {"external": True}}), "networks: Extra inputs"),
        (lambda c: c.update(include=["other.yml"]), "include: Extra inputs"),
        (set_web(user="0:0"), "user: String should match"),
        (set_web(read_only=False), "read_only"),
        (lambda c: c["services"]["web"].pop("read_only"), "read_only: Field required"),
        (set_web(user="root"), "user: String should match"),
        (lambda c: c["services"]["web"].pop("user"), "user: Field required"),
        (lambda c: c["services"]["web"].pop("mem_limit"), "mem_limit: Field required"),
        (lambda c: c["services"]["web"].pop("pids_limit"), "pids_limit: Field required"),
        (lambda c: c["services"]["web"].pop("healthcheck"), "healthcheck: Field required"),
        (set_web(mem_limit="2g"), "at most 1g"),
        (set_web(mem_limit="1g"), "add up to at most 1g"),
        (set_web(cpus=2.0), "cpus: Input should be less than"),
        (set_web(pids_limit=-1), "pids_limit"),
        (set_web(tmpfs=["/tmp"]), "tmpfs must look like"),
        (set_web(tmpfs=["/tmp:mode=1777"]), "tmpfs needs a size"),
        (set_web(tmpfs=["/tmp:size=1g"]), "at most 512m"),
        (set_web(tmpfs=["/tmp:size=1m,exec"]), "tmpfs allows"),
        (set_web(environment={"KEY": "${HOME}"}), '"$" is not allowed'),
        (set_web(depends_on=["nope"]), "unknown services: nope"),
        (set_db(depends_on=["web"]), "cycle"),
        (set_db(image="redis"), "must be pinned"),
        (set_db(image="redis:latest"), "must be pinned"),
        (set_db(image="localhost:5000/redis"), "must be pinned"),
        (set_db(build="./services/web"), "either image or build"),
        (set_web(build="."), "must be a subdirectory"),
        (set_web(build="../.."), "must be a subdirectory"),
        (set_web(build="/etc"), "must be a subdirectory"),
        (set_web(build="./missing"), "does not exist"),
    ],
)
def test_unsafe_or_unsupported_settings_are_rejected(
    root: Path, edit: EditYaml, change: Callable[[Any], object], message: str
) -> None:
    edit("docker-compose.yml", change)

    result = load_challenges(root)

    assert result.challenges == []
    assert message in result.problems[0].message


@pytest.mark.parametrize(
    "image", ["redis:8.0.3", "registry.example:5000/a/b:1.2", "redis@sha256:" + "a" * 64]
)
def test_pinned_images_are_accepted(root: Path, edit: EditYaml, image: str) -> None:
    edit("docker-compose.yml", set_db(image=image))

    assert load_challenges(root).problems == []


def test_services_start_after_their_dependencies(root: Path) -> None:
    assert load_challenges(root).challenges[0].compose.start_order() == [["db"], ["web"]]


@pytest.mark.parametrize("line", ["FROM python", "FROM python:latest", "FROM $IMAGE", "FROM"])
def test_base_images_must_be_pinned(root: Path, example: Path, line: str) -> None:
    (example / "services/web/Dockerfile").write_text(f"{line}\n")

    assert len(load_challenges(root).problems) == 1


def test_build_directories_may_not_contain_symlinks(root: Path, example: Path) -> None:
    (example / "services/web/passwd").symlink_to("/etc/passwd")

    assert "symbolic links" in load_challenges(root).problems[0].message
