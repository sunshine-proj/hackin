"""Levels of locked paths open one after another, and the server enforces it."""

from pathlib import Path

import pytest
from conftest import PASSWORD, sign_in
from fastapi.testclient import TestClient
from sqlalchemy import update
from sqlalchemy.orm import Session
from test_achievements import add_second_challenge, award

from hackin_api.catalog import sync_catalog
from hackin_api.models import Challenge, Role
from hackin_api.users import create_user

FIRST = "beginner-example-001"
SECOND = "beginner-second-001"
FLAG = {"flag": "HACKIN{wrong}"}


def write_paths(challenges: Path, locked: bool = True) -> None:
    (challenges / "paths.yml").write_text(
        "schema_version: 1\npaths:\n"
        f"  - {{id: game, name: Game, description: Text, locked: {str(locked).lower()},"
        f" challenges: [{FIRST}, {SECOND}]}}\n"
    )


def reload(client: TestClient, database: Session, challenges: Path) -> None:
    client.app.state.catalog = sync_catalog(database, challenges)  # type: ignore[attr-defined]


@pytest.fixture
def game(client: TestClient, database: Session, challenges: Path) -> TestClient:
    """The player "ada" in a game whose second level waits for the first."""
    add_second_challenge(challenges)
    write_paths(challenges)
    reload(client, database, challenges)
    return sign_in(client, "ada")


def test_the_first_level_is_open_and_the_next_is_locked(game: TestClient) -> None:
    listed = {c["id"]: c["locked_by"] for c in game.get("/api/challenges").json()["challenges"]}
    assert listed == {FIRST: None, SECOND: "Example challenge"}

    path = game.get("/api/paths").json()[0]
    assert path["locked"] is True
    assert [c["locked_by"] for c in path["challenges"]] == [None, "Example challenge"]


def test_a_locked_level_hides_its_content(game: TestClient) -> None:
    detail = game.get(f"/api/challenges/{SECOND}").json()

    assert detail["locked_by"] == "Example challenge"
    assert (detail["guide"], detail["objectives"], detail["hints"]) == ("", [], [])
    assert detail["description"]
    assert game.get(f"/api/challenges/{FIRST}").json()["guide"]


def test_a_locked_level_cannot_be_played(game: TestClient) -> None:
    started = game.post(f"/api/challenges/{SECOND}/instances")
    assert started.status_code == 403
    assert started.json()["detail"] == "Complete Example challenge first."

    hint = game.post(f"/api/challenges/{SECOND}/hints/look-at-headers/reveal")
    assert hint.status_code == 403
    assert game.post(f"/api/challenges/{FIRST}/instances").status_code == 202


def test_completing_a_level_opens_the_next(game: TestClient, database: Session) -> None:
    award(database, "ada", "find-header", 40)
    assert game.get(f"/api/challenges/{SECOND}").json()["locked_by"] is not None

    award(database, "ada", "find-page", 60)

    detail = game.get(f"/api/challenges/{SECOND}").json()
    assert detail["locked_by"] is None
    assert detail["guide"]
    assert game.post(f"/api/challenges/{SECOND}/instances").status_code == 202


def test_a_lab_started_before_the_lock_earns_nothing(
    client: TestClient, database: Session, challenges: Path
) -> None:
    add_second_challenge(challenges)
    reload(client, database, challenges)
    player = sign_in(client, "ada")
    instance = player.post(f"/api/challenges/{SECOND}/instances").json()["id"]

    write_paths(challenges)
    reload(client, database, challenges)

    for action, body in (("submit", FLAG), ("check", None)):
        url = f"/api/instances/{instance}/objectives/find-header/{action}"
        assert player.post(url, json=body).status_code == 403


def test_hidden_levels_do_not_lock_the_rest(game: TestClient, database: Session) -> None:
    database.execute(update(Challenge).where(Challenge.id == FIRST).values(publication=False))
    database.commit()

    assert game.get(f"/api/challenges/{SECOND}").json()["locked_by"] is None


def test_unlocked_paths_lock_nothing(
    client: TestClient, database: Session, challenges: Path
) -> None:
    add_second_challenge(challenges)
    write_paths(challenges, locked=False)
    reload(client, database, challenges)
    player = sign_in(client, "ada")

    assert player.get("/api/paths").json()[0]["locked"] is False
    assert player.post(f"/api/challenges/{SECOND}/instances").status_code == 202


def test_administrators_are_never_locked_out(
    game: TestClient, database: Session, client: TestClient
) -> None:
    create_user(database, "root", PASSWORD, Role.ADMIN)
    admin = sign_in(TestClient(client.app), "root")

    assert admin.get(f"/api/challenges/{SECOND}").json()["locked_by"] is None
    assert admin.post(f"/api/challenges/{SECOND}/instances").status_code == 202
