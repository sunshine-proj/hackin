"""Fixtures for tests that need a lab, with a stand-in for the provisioning service."""

from collections.abc import Callable

import httpx
import pytest
from conftest import PASSWORD, make_client, sign_in
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from hackin_api.models import Role
from hackin_api.provisioner import Provisioner
from hackin_api.supervisor import Supervisor
from hackin_api.users import create_user

START = "/api/challenges/beginner-example-001/instances"


class FakeEngine:
    """Stands in for the provisioning service and tracks which labs exist."""

    def __init__(self) -> None:
        self.labs: set[str] = set()
        self.broken: set[str] = set()
        self.calls: list[str] = []
        self.start_error: str | None = None
        self.down = False
        self.checks: dict[str, bool] = {}
        self.during_start: Callable[[], object] = lambda: None

    def handle(self, request: httpx.Request) -> httpx.Response:
        if self.down:
            raise httpx.ConnectError("refused")
        if request.url.path == "/reconcile":
            return httpx.Response(200, json={lab: lab not in self.broken for lab in self.labs})
        if "/checks/" in request.url.path:
            objective_id = request.url.path.rpartition("/")[2]
            return httpx.Response(200, json=self.checks[objective_id])
        if request.url.path.endswith("/logs"):
            return httpx.Response(200, json={"web": "hello"})
        self.calls.append(request.method)
        instance_id = request.url.path.rpartition("/")[2]
        if request.method == "DELETE":
            self.labs.discard(instance_id)
        elif self.start_error:
            return httpx.Response(409, json={"detail": self.start_error})
        else:
            self.during_start()
            self.labs.add(instance_id)
        return httpx.Response(204)


class Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def lab_engine() -> FakeEngine:
    return FakeEngine()


@pytest.fixture
def clock() -> Clock:
    return Clock()


@pytest.fixture
def provisioner(lab_engine: FakeEngine) -> Provisioner:
    return Provisioner("http://engine", httpx.MockTransport(lab_engine.handle))


@pytest.fixture
def supervisor(
    session_factory: sessionmaker[Session], provisioner: Provisioner, clock: Clock
) -> Supervisor:
    """A supervisor that does its work immediately, whenever a test calls tick()."""
    return Supervisor(session_factory, provisioner, run=lambda job: job(), clock=clock)


def start(client: TestClient) -> str:
    response = client.post(START)
    assert response.status_code == 202, response.text
    assert response.json()["state"] == "starting"
    return str(response.json()["id"])


def state(client: TestClient, instance_id: str) -> str:
    return str(client.get(f"/api/instances/{instance_id}").json()["state"])


@pytest.fixture
def running(signed_in: TestClient, supervisor: Supervisor) -> str:
    instance_id = start(signed_in)
    supervisor.tick()
    assert state(signed_in, instance_id) == "running"
    return instance_id


@pytest.fixture
def other_client(
    client: TestClient, session_factory: sessionmaker[Session], provisioner: Provisioner
) -> TestClient:
    """A second player, signed in to the same platform."""
    with session_factory() as database:
        create_user(database, "grace", PASSWORD, Role.PLAYER)
    return sign_in(make_client(session_factory, provisioner), "grace")
