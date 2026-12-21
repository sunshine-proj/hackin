from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import update
from sqlalchemy.orm import Session
from starlette.websockets import WebSocketDisconnect

from hackin_api.models import Challenge, Role, User

ORIGIN = {"Origin": "http://testserver"}


@pytest.fixture(autouse=True)
def terminal_access(client: TestClient, database: Session) -> None:
    """Make the example challenge a terminal lab."""
    database.execute(update(Challenge).values(access="terminal"))
    database.commit()


def connect(client: TestClient, instance_id: str, headers: dict[str, str] = ORIGIN) -> Any:  # noqa: ANN401
    return client.websocket_connect(f"/api/instances/{instance_id}/terminal", headers=headers)


def assert_refused(client: TestClient, instance_id: str, headers: dict[str, str] = ORIGIN) -> None:
    with pytest.raises(WebSocketDisconnect) as refusal, connect(client, instance_id, headers):
        pass
    assert refusal.value.code == 1008


def test_messages_are_passed_on_in_both_directions(signed_in: TestClient, running: str) -> None:
    instance = signed_in.get(f"/api/instances/{running}").json()
    assert (instance["access"], instance["url"]) == ("terminal", None)

    with connect(signed_in, running) as terminal:
        terminal.send_bytes(b"ls\n")
        assert terminal.receive_bytes() == b"echo ls\n"
        terminal.send_text('{"type": "resize"}')
        assert terminal.receive_bytes() == b'echo {"type": "resize"}'


def test_the_connection_closes_when_the_terminal_ends(signed_in: TestClient, running: str) -> None:
    with connect(signed_in, running) as terminal:
        terminal.send_bytes(b"exit")
        with pytest.raises(WebSocketDisconnect):
            terminal.receive_bytes()


@pytest.mark.parametrize(
    "headers",
    [{}, {"Origin": "http://evil.example"}, {"Origin": "http://testserver:8481"}],
)
def test_other_origins_are_refused(
    signed_in: TestClient, running: str, headers: dict[str, str]
) -> None:
    assert_refused(signed_in, running, headers)


def test_a_session_is_required(signed_in: TestClient, running: str) -> None:
    signed_in.cookies.clear()

    assert_refused(signed_in, running)


def test_only_the_owner_may_connect(
    other_client: TestClient, running: str, database: Session
) -> None:
    assert_refused(other_client, running)
    assert_refused(other_client, "ffffffffffffffff")

    database.execute(update(User).where(User.username == "grace").values(role=Role.ADMIN))
    database.commit()
    assert_refused(other_client, running)


def test_labs_without_a_terminal_are_refused(
    signed_in: TestClient, running: str, database: Session
) -> None:
    database.execute(update(Challenge).values(access="http"))
    database.commit()

    assert_refused(signed_in, running)


@pytest.mark.parametrize("action", ["stop", "sign out"])
def test_the_terminal_closes_after_stopping_or_signing_out(
    signed_in: TestClient, running: str, action: str
) -> None:
    app = signed_in.app
    assert isinstance(app, FastAPI)
    app.state.terminal_recheck_seconds = 0.05

    with connect(signed_in, running) as terminal:
        if action == "stop":
            signed_in.post(f"/api/instances/{running}/stop")
        else:
            signed_in.delete("/api/session")
        with pytest.raises(WebSocketDisconnect):
            terminal.receive_bytes()
