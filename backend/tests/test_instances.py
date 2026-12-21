from collections.abc import Callable
from datetime import timedelta

import httpx
import pytest
from conftest import LIMITS, PASSWORD, sign_in
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from hackin_api.main import build_app
from hackin_api.models import AuditEvent, Instance, Role, User, utc_now
from hackin_api.provisioner import Provisioner
from hackin_api.supervisor import RETRY_SECONDS, Supervisor
from hackin_api.users import create_user

START = "/api/challenges/beginner-example-001/instances"


class FakeEngine:
    """Stands in for the provisioning service and tracks which labs exist."""

    def __init__(self) -> None:
        self.labs: set[str] = set()
        self.calls: list[str] = []
        self.start_error: str | None = None
        self.down = False
        self.during_start: Callable[[], object] = lambda: None

    def handle(self, request: httpx.Request) -> httpx.Response:
        if self.down:
            raise httpx.ConnectError("refused")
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
def supervisor(
    session_factory: sessionmaker[Session], lab_engine: FakeEngine, clock: Clock
) -> Supervisor:
    """A supervisor that does its work immediately, whenever a test calls tick()."""
    provisioner = Provisioner("http://engine", httpx.MockTransport(lab_engine.handle))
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
def other_client(client: TestClient, session_factory: sessionmaker[Session]) -> TestClient:
    """A second player, signed in to the same platform."""
    with session_factory() as database:
        create_user(database, "grace", PASSWORD, Role.PLAYER)
    return sign_in(TestClient(build_app({}, session_factory, LIMITS)), "grace")


def test_a_started_lab_gets_an_address_and_an_end_time(
    signed_in: TestClient, running: str, lab_engine: FakeEngine
) -> None:
    [instance] = signed_in.get("/api/instances").json()

    assert instance["url"] == f"http://{running}.localhost:8481/"
    assert instance["challenge_name"] == "Example challenge"
    assert instance["expires_at"] is not None
    assert lab_engine.labs == {running}


def test_the_address_is_hidden_until_the_lab_runs(signed_in: TestClient) -> None:
    assert signed_in.post(START).json()["url"] is None


def test_stopping_removes_the_lab_and_can_be_repeated(
    signed_in: TestClient, supervisor: Supervisor, running: str, lab_engine: FakeEngine
) -> None:
    for expected in ("stopping", "stopping"):
        response = signed_in.post(f"/api/instances/{running}/stop")
        assert (response.status_code, response.json()["state"]) == (202, expected)
    supervisor.tick()

    assert signed_in.post(f"/api/instances/{running}/stop").json()["state"] == "stopped"
    assert lab_engine.labs == set()
    assert signed_in.get("/api/instances").json() == []


def test_resetting_recreates_the_lab_with_the_same_address_and_end_time(
    signed_in: TestClient, supervisor: Supervisor, running: str, lab_engine: FakeEngine
) -> None:
    before = signed_in.get(f"/api/instances/{running}").json()

    assert signed_in.post(f"/api/instances/{running}/reset").json()["state"] == "starting"
    assert signed_in.post(f"/api/instances/{running}/reset").status_code == 409
    supervisor.tick()

    assert signed_in.get(f"/api/instances/{running}").json() == before
    assert lab_engine.calls == ["PUT", "PUT"]


def test_a_failed_start_is_cleaned_up_and_explained(
    signed_in: TestClient, supervisor: Supervisor, lab_engine: FakeEngine
) -> None:
    lab_engine.start_error = "startup_timeout"
    instance_id = start(signed_in)
    supervisor.tick()
    supervisor.tick()

    body = signed_in.get(f"/api/instances/{instance_id}").json()
    assert (body["state"], body["error"]) == ("failed", "The lab took too long to start.")
    assert lab_engine.calls == ["PUT", "DELETE"]
    start(signed_in)


def test_removal_is_retried_until_the_provisioner_answers(
    signed_in: TestClient,
    supervisor: Supervisor,
    running: str,
    lab_engine: FakeEngine,
    clock: Clock,
) -> None:
    signed_in.post(f"/api/instances/{running}/stop")
    lab_engine.down = True
    supervisor.tick()
    assert state(signed_in, running) == "stopping"

    lab_engine.down = False
    supervisor.tick()
    assert state(signed_in, running) == "stopping", "retried too early"

    clock.now += RETRY_SECONDS
    supervisor.tick()
    assert state(signed_in, running) == "stopped"


def test_expired_labs_are_removed(
    signed_in: TestClient,
    supervisor: Supervisor,
    running: str,
    lab_engine: FakeEngine,
    database: Session,
) -> None:
    database.execute(update(Instance).values(expires_at=utc_now() - timedelta(seconds=1)))
    database.commit()
    supervisor.tick()

    assert state(signed_in, running) == "expired"
    assert lab_engine.labs == set()


def test_a_stop_during_startup_wins_and_leaves_no_lab(
    signed_in: TestClient, supervisor: Supervisor, lab_engine: FakeEngine
) -> None:
    instance_id = start(signed_in)

    def stop_meanwhile() -> None:
        signed_in.post(f"/api/instances/{instance_id}/stop")
        supervisor.tick()

    lab_engine.during_start = stop_meanwhile
    supervisor.tick()

    assert state(signed_in, instance_id) == "stopped"
    assert lab_engine.calls == ["PUT", "DELETE", "DELETE"]
    assert lab_engine.labs == set()


def test_a_start_queued_twice_does_not_disturb_the_running_lab(
    signed_in: TestClient,
    supervisor: Supervisor,
    session_factory: sessionmaker[Session],
    lab_engine: FakeEngine,
) -> None:
    instance_id = start(signed_in)
    late_jobs: list[Callable[[], None]] = []
    provisioner = Provisioner("http://engine", httpx.MockTransport(lab_engine.handle))
    Supervisor(session_factory, provisioner, run=late_jobs.append).tick()
    supervisor.tick()

    late_jobs[0]()

    assert state(signed_in, instance_id) == "running"
    assert lab_engine.calls == ["PUT"]


def test_unfinished_work_continues_after_a_restart(
    signed_in: TestClient, session_factory: sessionmaker[Session], supervisor: Supervisor
) -> None:
    lost_jobs: list[object] = []
    provisioner = Provisioner("http://engine", httpx.MockTransport(FakeEngine().handle))
    instance_id = start(signed_in)
    Supervisor(session_factory, provisioner, run=lost_jobs.append).tick()
    assert len(lost_jobs) == 1

    supervisor.tick()

    assert state(signed_in, instance_id) == "running"


def test_a_player_can_have_only_one_active_lab(signed_in: TestClient, running: str) -> None:
    response = signed_in.post(START)

    assert response.status_code == 409
    assert "already have an active lab" in response.json()["detail"]
    assert "already have" in signed_in.get("/api/challenges").json()["start_blocker"]


def test_the_database_refuses_a_second_active_lab(database: Session, running: str) -> None:
    existing = database.get_one(Instance, running)
    database.add(
        Instance(user_id=existing.user_id, challenge_id=existing.challenge_id, content_version=1)
    )

    with pytest.raises(IntegrityError):
        database.commit()


def test_the_platform_limits_active_labs(
    signed_in: TestClient, other_client: TestClient, database: Session
) -> None:
    start(signed_in)
    start(other_client)
    create_user(database, "alan", PASSWORD, Role.PLAYER)
    signed_in.delete("/api/session")
    sign_in(signed_in, "alan")

    response = signed_in.post(START)

    assert response.status_code == 409
    assert "places are in use" in response.json()["detail"]


def test_players_cannot_see_or_control_other_players_labs(
    other_client: TestClient, running: str, signed_in: TestClient
) -> None:
    path = f"/api/instances/{running}"
    responses = [
        other_client.get(path),
        other_client.post(f"{path}/stop"),
        other_client.post(f"{path}/reset"),
        other_client.get("/api/instances/ffffffffffffffff"),
    ]

    assert {(r.status_code, r.text) for r in responses} == {
        (404, '{"detail":"Instance not found."}')
    }
    assert other_client.get("/api/instances").json() == []
    assert state(signed_in, running) == "running"


def test_administrators_can_control_other_players_labs(
    other_client: TestClient, running: str, database: Session
) -> None:
    database.execute(update(User).where(User.username == "grace").values(role=Role.ADMIN))
    database.commit()

    assert other_client.post(f"/api/instances/{running}/stop").status_code == 202


def test_unknown_challenges_cannot_be_started(signed_in: TestClient) -> None:
    assert signed_in.post("/api/challenges/nope/instances").status_code == 404


def test_lifecycle_actions_are_audited(
    signed_in: TestClient, supervisor: Supervisor, running: str, database: Session
) -> None:
    signed_in.post(f"/api/instances/{running}/stop")
    supervisor.tick()

    events = database.scalars(select(AuditEvent).order_by(AuditEvent.id)).all()
    assert [(event.action, event.outcome, event.actor_id is not None) for event in events] == [
        ("start", "requested", True),
        ("start", "succeeded", False),
        ("stop", "requested", True),
        ("remove", "stopped", False),
    ]
