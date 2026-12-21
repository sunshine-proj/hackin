from pathlib import Path

import pytest
from fake_docker import FakeDocker
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketDisconnect
from test_provisioner import CHALLENGE, ID, make_provisioner

from hackin_challenges import Challenge
from hackin_engine.main import build_app


@pytest.fixture
def docker() -> FakeDocker:
    return FakeDocker()


@pytest.fixture
def client(docker: FakeDocker, example: Challenge, routes_directory: Path) -> TestClient:
    return TestClient(build_app(make_provisioner(docker, example, routes_directory)))


def test_instances_can_be_started_and_removed(client: TestClient, docker: FakeDocker) -> None:
    assert client.put(f"/instances/{ID}", json={"challenge_id": CHALLENGE}).status_code == 204
    assert client.delete(f"/instances/{ID}").status_code == 204
    assert client.delete(f"/instances/{ID}").status_code == 204
    assert docker.networks_by_name == {}


def test_unknown_challenges_are_refused(client: TestClient, docker: FakeDocker) -> None:
    response = client.put(f"/instances/{ID}", json={"challenge_id": "../../etc"})

    assert response.status_code == 404
    assert docker.calls == []


@pytest.mark.parametrize("instance_id", ["short", "A" * 16, "0123456789abcde.", "0" * 17])
def test_malformed_instance_ids_are_refused(client: TestClient, instance_id: str) -> None:
    assert client.delete(f"/instances/{instance_id}").status_code == 422


def test_failures_return_only_a_code(client: TestClient, docker: FakeDocker) -> None:
    docker.fail_on = "create web"

    response = client.put(f"/instances/{ID}", json={"challenge_id": CHALLENGE})

    assert response.status_code == 409
    assert response.json() == {"detail": "docker_error"}


def test_labs_without_a_terminal_refuse_connections(client: TestClient) -> None:
    client.put(f"/instances/{ID}", json={"challenge_id": CHALLENGE})

    for instance_id in (ID, "f" * 16, "malformed"):
        with pytest.raises(WebSocketDisconnect):
            with client.websocket_connect(f"/instances/{instance_id}/terminal"):
                pass
