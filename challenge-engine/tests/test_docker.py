"""Tests with real containers: pytest -m docker. Each run removes what it creates."""

import secrets
import time
from collections.abc import Iterator
from ipaddress import IPv4Network
from pathlib import Path

import docker
import pytest
from docker import DockerClient
from docker.models.containers import Container
from fastapi.testclient import TestClient
from starlette.testclient import WebSocketTestSession
from starlette.websockets import WebSocketDisconnect

from hackin_challenges import Challenge
from hackin_challenges.loader import load_challenge
from hackin_engine.errors import ProvisionError
from hackin_engine.main import build_app
from hackin_engine.provisioner import LABEL_PLATFORM, LABEL_ROLE, PROXY_ROLE, Provisioner
from hackin_engine.routes import RouteStore

pytestmark = pytest.mark.docker

IMAGE = "python:3.12.16-slim"
# Keep the image and options in line with docker-compose.yml.
PROXY_IMAGE = "traefik:v3.8.3"
PROXY_OPTIONS = [
    "--entrypoints.labs.address=:8080",
    "--entrypoints.ping.address=127.0.0.1:8082",
    "--ping.entrypoint=ping",
    "--providers.file.directory=/routes",
    "--providers.file.watch=true",
    "--providers.providersthrottleduration=100ms",
    "--global.checknewversion=false",
    "--global.sendanonymoususage=false",
]
# Unique values let several runs share one Docker host.
CHALLENGE = f"beginner-example-{secrets.token_hex(4)}"
POOL = IPv4Network(f"10.214.{secrets.randbelow(256)}.0/24")

CONNECT = """
import socket, sys
try:
    socket.create_connection((sys.argv[1], int(sys.argv[2])), 2).close()
except OSError:
    sys.exit(1)
"""


@pytest.fixture(scope="module")
def client() -> Iterator[DockerClient]:
    client = docker.from_env()
    yield client
    for image in client.images.list(name=f"hackin-lab/{CHALLENGE}/web"):
        client.images.remove(str(image.id), force=True)
    client.close()


@pytest.fixture
def platform(client: DockerClient, routes_directory: Path) -> Iterator[str]:
    """A unique platform name with its own lab proxy."""
    name = f"hackin-test-{secrets.token_hex(4)}"
    filters: dict[str, str | list[str] | bool] = {"label": f"{LABEL_PLATFORM}={name}"}
    try:
        client.containers.run(
            PROXY_IMAGE,
            PROXY_OPTIONS,
            name=f"{name}-proxy",
            labels={LABEL_PLATFORM: name, LABEL_ROLE: PROXY_ROLE},
            volumes={str(routes_directory): {"bind": "/routes", "mode": "ro"}},
            detach=True,
        )
        yield name
    finally:
        for container in client.containers.list(all=True, filters=filters):
            container.remove(force=True, v=True)
        for network in client.networks.list(filters=filters):
            network.remove()


@pytest.fixture
def provisioner(
    client: DockerClient, platform: str, example_directory: Path, routes_directory: Path
) -> Provisioner:
    dockerfile = example_directory / "services/web/Dockerfile"
    dockerfile.write_text(
        f'FROM {IMAGE}\nCMD ["python", "-m", "http.server", "8080", "--directory", "/usr/share"]\n'
    )
    compose = example_directory / "docker-compose.yml"
    probe = "import urllib.request as r; r.urlopen('http://127.0.0.1:8080/')"
    text = compose.read_text().replace(
        '["CMD", "wget", "-q", "-O", "/dev/null", "http://127.0.0.1:8080/"]',
        f'["CMD", "python", "-c", "{probe}"]',
    )
    text = text.replace("interval: 5s", "interval: 500ms").replace("cpus: 0.25", "cpus: 1.0")
    compose.write_text(text)
    manifest = example_directory / "challenge.yml"
    manifest.write_text(manifest.read_text().replace("beginner-example-001", CHALLENGE))
    return make_provisioner(client, platform, load_challenge(example_directory), routes_directory)


def make_provisioner(
    client: DockerClient, platform: str, challenge: Challenge, routes: Path
) -> Provisioner:
    return Provisioner(client, {CHALLENGE: challenge}, RouteStore(routes, POOL), platform, POOL)


def instance_containers(client: DockerClient, instance_id: str) -> dict[str, Container]:
    label = f"org.hackin.instance={instance_id}"
    containers = client.containers.list(all=True, filters={"label": label})
    return {container.labels["org.hackin.service"]: container for container in containers}


def can_connect(container: Container, host: str, port: int) -> bool:
    result = container.exec_run(["python", "-c", CONNECT, host, str(port)])
    return bool(result.exit_code == 0)


def is_routed(proxy: Container, instance_id: str) -> bool:
    host = f"Host: {instance_id}.localhost"
    result = proxy.exec_run(["wget", "-q", "-O-", "--header", host, "http://127.0.0.1:8080/"])
    return bool(result.exit_code == 0)


def output(container: Container, *command: str) -> str:
    result = container.exec_run(list(command)).output
    assert isinstance(result, bytes)
    return result.decode().strip()


def address(container: Container) -> str:
    container.reload()
    networks = container.attrs["NetworkSettings"]["Networks"].values()
    return str(next(network["IPAddress"] for network in networks))


def test_instances_are_isolated_limited_and_removable(
    client: DockerClient, platform: str, provisioner: Provisioner
) -> None:
    first, second = secrets.token_hex(8), secrets.token_hex(8)
    provisioner.start(first, CHALLENGE)
    provisioner.start(second, CHALLENGE)
    web = instance_containers(client, first)["web"]
    other = instance_containers(client, second)["web"]
    proxy = client.containers.get(f"{platform}-proxy")

    # Services reach each other, and the proxy reaches the lab.
    assert can_connect(web, "db", 6379)
    assert is_routed(proxy, first)

    # The proxy, which joins every lab network, does not pass requests between labs.
    script = (
        "import http.client, sys; c = http.client.HTTPConnection(sys.argv[1], 8080, timeout=3); "
        "c.request('GET', '/', headers={'Host': sys.argv[2]}); print(c.getresponse().status)"
    )
    for target in (first, second):
        host = f"{target}.localhost"
        assert output(web, "python", "-c", script, f"{platform}-proxy", host) == "404"

    # Labs reach neither other labs, the internet, nor the host.
    assert not can_connect(web, address(other), 8080)
    assert not can_connect(web, "1.1.1.1", 443)
    routes = output(web, "cat", "/proc/net/route").splitlines()[1:]
    assert all(route.split()[1] != "00000000" for route in routes), "lab has a default route"
    network = client.networks.get(f"{platform}-lab-{first}")
    assert not network.attrs["IPAM"]["Config"][0].get("Gateway")

    # The limits are in effect inside the container.
    assert output(web, "cat", "/sys/fs/cgroup/memory.max") == str(64 * 1024**2)
    assert output(web, "cat", "/sys/fs/cgroup/memory.swap.max") == "0"
    assert output(web, "cat", "/sys/fs/cgroup/pids.max") == "64"
    status = output(web, "cat", "/proc/self/status")
    assert "CapBnd:\t0000000000000000" in status and "NoNewPrivs:\t1" in status
    assert output(web, "id", "-u") == "10001"
    assert web.exec_run(["touch", "/usr/share/x"]).exit_code != 0
    assert web.exec_run(["touch", "/tmp/x"]).exit_code == 0

    # No service may use a volume, including one that its image declares.
    for container in instance_containers(client, first).values():
        assert all(mount["Type"] != "volume" for mount in container.attrs["Mounts"])

    provisioner.remove(first)
    provisioner.remove(first)
    assert instance_containers(client, first) == {}
    assert len(client.networks.list(filters={"label": f"{LABEL_PLATFORM}={platform}"})) == 1
    proxy.reload()
    assert proxy.status == "running"
    assert is_routed(proxy, second)


def test_a_reset_restores_the_initial_state(client: DockerClient, provisioner: Provisioner) -> None:
    instance_id = secrets.token_hex(8)
    provisioner.start(instance_id, CHALLENGE)
    instance_containers(client, instance_id)["web"].exec_run(["touch", "/tmp/changed"])

    provisioner.start(instance_id, CHALLENGE)

    web = instance_containers(client, instance_id)["web"]
    assert web.exec_run(["test", "-e", "/tmp/changed"]).exit_code == 1


def test_a_crashing_service_fails_the_start_and_is_cleaned_up(
    client: DockerClient,
    platform: str,
    example_directory: Path,
    provisioner: Provisioner,
    routes_directory: Path,
) -> None:
    (example_directory / "services/web/Dockerfile").write_text(f'FROM {IMAGE}\nCMD ["false"]\n')
    instance_id = secrets.token_hex(8)

    with pytest.raises(ProvisionError, match="unhealthy"):
        provisioner.start(instance_id, CHALLENGE)

    assert instance_containers(client, instance_id) == {}
    assert client.networks.list(filters={"label": f"{LABEL_PLATFORM}={platform}"}) == []
    assert list(routes_directory.iterdir()) == []


def test_reconciling_repairs_the_route_and_notices_dead_labs(
    client: DockerClient, platform: str, provisioner: Provisioner
) -> None:
    instance_id = secrets.token_hex(8)
    provisioner.start(instance_id, CHALLENGE)
    proxy = client.containers.get(f"{platform}-proxy")
    client.networks.get(f"{platform}-lab-{instance_id}").disconnect(proxy)
    assert not is_routed(proxy, instance_id)

    assert provisioner.reconcile() == {instance_id: True}
    assert is_routed(proxy, instance_id)

    instance_containers(client, instance_id)["db"].kill()
    assert provisioner.reconcile() == {instance_id: False}


def test_checks_and_logs_use_the_running_lab(
    client: DockerClient, platform: str, example_directory: Path, provisioner: Provisioner
) -> None:
    manifest = example_directory / "challenge.yml"
    text = manifest.read_text()
    head, _, _ = text.rpartition("  - objective: find-page")
    check = """  - objective: find-page
    type: check
    service: web
    command: ["test", "-e", "/tmp/done"]
"""
    head = head.replace(
        "    - id: find-page\n      type: flag", "    - id: find-page\n      type: check"
    )
    manifest.write_text(head + check)
    routes = example_directory.parents[1] / "routes"
    challenge = load_challenge(example_directory)
    provisioner = make_provisioner(client, platform, challenge, routes)
    instance_id = secrets.token_hex(8)
    provisioner.start(instance_id, CHALLENGE)
    web = instance_containers(client, instance_id)["web"]

    assert provisioner.run_check(instance_id, "find-page") is False
    output(web, "touch", "/tmp/done")
    assert provisioner.run_check(instance_id, "find-page") is True
    for objective_id in ("find-header", "nope"):
        with pytest.raises(ProvisionError, match="check_unavailable"):
            provisioner.run_check(instance_id, objective_id)

    output(web, "sh", "-c", "printf 'x\\033[2Jy HACKIN{secret}\\n' > /proc/7/fd/2")
    logs = provisioner.read_logs(instance_id)
    assert logs.keys() == {"web", "db"}
    assert "x[2Jy [redacted]" in logs["web"]


def read_until(websocket: WebSocketTestSession, text: str) -> str:
    received = ""
    while text not in received:
        received += websocket.receive_bytes().decode()
    return received


def test_a_terminal_runs_in_the_lab_and_ends_with_the_connection(
    client: DockerClient, platform: str, provisioner: Provisioner, example_directory: Path
) -> None:
    manifest = example_directory / "challenge.yml"
    expose = 'protocol: terminal\n      command: ["/bin/bash", "--norc"]\n'
    manifest.write_text(manifest.read_text().replace("protocol: http\n      port: 8080\n", expose))
    routes = example_directory.parents[1] / "routes"
    challenge = load_challenge(example_directory)
    provisioner = make_provisioner(client, platform, challenge, routes)
    instance_id = secrets.token_hex(8)
    provisioner.start(instance_id, CHALLENGE)
    web = instance_containers(client, instance_id)["web"]
    assert list(routes.iterdir()) == [], "terminal labs need no route"

    api = TestClient(build_app(provisioner))
    path = f"/instances/{instance_id}/terminal"
    with api.websocket_connect(path) as terminal:
        terminal.send_text('{"type": "resize", "cols": 101, "rows": 31}')
        terminal.send_bytes(b"sleep 1000 & stty size; id -u; grep NoNewPrivs /proc/$$/status\n")
        output_text = read_until(terminal, "NoNewPrivs:\t1")
        assert "31 101" in output_text and "10001" in output_text
        assert "sleep" in output(web, "sh", "-c", "cat /proc/[0-9]*/comm")
        with api.websocket_connect(path), api.websocket_connect(path):
            with pytest.raises(WebSocketDisconnect), api.websocket_connect(path):
                pass

    deadline = time.monotonic() + 10
    while {"bash", "sleep"} & set(output(web, "sh", "-c", "cat /proc/[0-9]*/comm").split()):
        assert time.monotonic() < deadline, output(web, "sh", "-c", "cat /proc/[0-9]*/stat")
        time.sleep(0.2)

    with api.websocket_connect(path) as terminal:
        terminal.send_bytes(b"echo ready-$((40 + 2))\n")
        read_until(terminal, "ready-42")
        provisioner.remove(instance_id)
        with pytest.raises(WebSocketDisconnect):
            while True:
                terminal.receive_bytes()
    with pytest.raises(WebSocketDisconnect), api.websocket_connect(path):
        pass
