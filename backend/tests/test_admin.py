import shutil
from pathlib import Path

import pytest
from conftest import PASSWORD, make_client, sign_in
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from labs import START, FakeEngine
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from hackin_api import admin
from hackin_api.catalog import sync_catalog
from hackin_api.models import AuditEvent, Role
from hackin_api.provisioner import Provisioner
from hackin_api.users import create_user

ID = "beginner-example-001"


@pytest.fixture
def admin_client(client: TestClient, database: Session) -> TestClient:
    """The administrator "root", using the same app as the player "ada"."""
    create_user(database, "root", PASSWORD, Role.ADMIN)
    return sign_in(TestClient(client.app), "root")


def test_every_route_is_for_administrators_only(
    client: TestClient, session_factory: sessionmaker[Session], provisioner: Provisioner
) -> None:
    player = sign_in(make_client(session_factory, provisioner), "ada")
    checked = 0
    for route in admin.router.routes:
        assert isinstance(route, APIRoute)
        for method in route.methods or ():
            assert client.request(method, route.path).status_code == 401
            assert player.request(method, route.path).status_code == 403
            checked += 1
    assert checked >= 9


def test_accounts_can_be_created_and_changed(admin_client: TestClient, client: TestClient) -> None:
    body = {"username": "Bob", "password": PASSWORD, "role": "player"}
    assert admin_client.post("/api/admin/users", json=body).status_code == 201
    names = [user["username"] for user in admin_client.get("/api/admin/users").json()]
    assert names == ["ada", "bob", "root"]

    bob = sign_in(client, "bob")
    assert bob.get("/api/admin/users").status_code == 403
    admin_client.patch("/api/admin/users/bob", json={"role": "admin"})
    assert bob.get("/api/admin/users").status_code == 200

    new_password = {"password": "a different password"}
    response = admin_client.post("/api/admin/users/bob/password", json=new_password)
    assert response.status_code == 204
    assert bob.get("/api/session").status_code == 401


@pytest.mark.parametrize(
    ("username", "password", "message"),
    [
        ("ada", PASSWORD, "already exists"),
        ("bad name", PASSWORD, "Usernames"),
        ("bob", "short", "12 to 256"),
    ],
)
def test_invalid_accounts_are_explained(
    admin_client: TestClient, username: str, password: str, message: str
) -> None:
    body = {"username": username, "password": password, "role": "player"}
    response = admin_client.post("/api/admin/users", json=body)

    assert response.status_code == 422
    assert message in response.json()["detail"]


def test_administrators_cannot_demote_themselves(admin_client: TestClient) -> None:
    response = admin_client.patch("/api/admin/users/root", json={"role": "player"})

    assert response.status_code == 409


def test_hiding_a_challenge_survives_a_restart(
    admin_client: TestClient, client: TestClient, database: Session, challenges: Path
) -> None:
    player = sign_in(client, "ada")
    path = f"/api/admin/challenges/{ID}"
    assert admin_client.patch(path, json={"published": False}).json()["published"] is False

    sync_catalog(database, challenges)

    assert player.get("/api/challenges").json()["challenges"] == []
    assert player.get(f"/api/challenges/{ID}").status_code == 404
    assert player.post(START).status_code == 404

    admin_client.patch(path, json={"published": True})
    assert len(player.get("/api/challenges").json()["challenges"]) == 1


def test_a_draft_can_be_previewed_and_published(
    admin_client: TestClient, client: TestClient, database: Session, challenges: Path
) -> None:
    player = sign_in(client, "ada")
    manifest = challenges / "beginner/example/challenge.yml"
    manifest.write_text(manifest.read_text().replace("published: true", "published: false"))
    sync_catalog(database, challenges)

    assert player.get(f"/api/challenges/{ID}").status_code == 404
    assert admin_client.get(f"/api/challenges/{ID}").json()["published"] is False
    assert admin_client.post(START).status_code == 202

    admin_client.patch(f"/api/admin/challenges/{ID}", json={"published": True})
    assert player.get(f"/api/challenges/{ID}").json()["published"] is True


def test_invalid_challenges_are_explained_and_cannot_be_published(
    admin_client: TestClient, client: TestClient, database: Session, challenges: Path
) -> None:
    (challenges / "beginner/example/README.md").unlink()
    shutil.copytree(challenges / "beginner/example", challenges / "beginner/other")
    client.app.state.catalog = sync_catalog(database, challenges)  # type: ignore[attr-defined]

    body = admin_client.get("/api/admin/challenges").json()
    assert [problem["path"] for problem in body["problems"]] == [
        "beginner/example",
        "beginner/other",
    ]
    assert "README.md" in body["problems"][0]["message"]
    [challenge] = body["challenges"]
    assert (challenge["available"], challenge["published"]) == (False, False)
    path = f"/api/admin/challenges/{ID}"
    assert admin_client.patch(path, json={"published": True}).status_code == 409
    assert admin_client.get(f"/api/challenges/{ID}").status_code == 404


def test_labs_can_be_inspected_and_stopped(
    admin_client: TestClient, running: str, lab_engine: FakeEngine
) -> None:
    [instance] = admin_client.get("/api/admin/instances").json()
    assert (instance["username"], instance["state"], instance["active"]) == ("ada", "running", True)
    assert admin_client.get(f"/api/admin/instances/{running}/logs").json() == {"web": "hello"}
    assert admin_client.get("/api/admin/instances/nope/logs").status_code == 404

    lab_engine.down = True
    assert admin_client.get(f"/api/admin/instances/{running}/logs").status_code == 502
    assert admin_client.post(f"/api/instances/{running}/stop").json()["state"] == "stopping"


def test_administrative_actions_are_audited(
    admin_client: TestClient, database: Session, running: str
) -> None:
    body = {"username": "bob", "password": PASSWORD, "role": "player"}
    admin_client.post("/api/admin/users", json=body)
    admin_client.patch(f"/api/admin/challenges/{ID}", json={"published": False})

    events = admin_client.get("/api/admin/audit").json()
    assert [(e["username"], e["action"], e["subject"], e["outcome"]) for e in events[:3]] == [
        ("root", "publish", ID, "hidden"),
        ("root", "create-user", "bob", "player"),
        (None, "start", running, "succeeded"),
    ]
    stored = database.scalars(select(AuditEvent)).all()
    assert not any(PASSWORD in str(vars(event)) for event in stored)
