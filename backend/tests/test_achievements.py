from datetime import date, timedelta
from pathlib import Path

import pytest
from conftest import make_client, sign_in
from fastapi.testclient import TestClient
from labs import FakeEngine
from sqlalchemy import select, update
from sqlalchemy.orm import Session, sessionmaker

from hackin_api.achievements import get_streaks, get_title
from hackin_api.catalog import sync_catalog
from hackin_api.instances import InstanceLimits
from hackin_api.models import Challenge, Objective, ObjectiveCompletion, ScoreEvent, User
from hackin_api.provisioner import Provisioner

ID = "beginner-example-001"
TODAY = date(2026, 3, 10)


def days(*ago: int) -> list[date]:
    return [TODAY - timedelta(days=n) for n in ago]


@pytest.mark.parametrize(
    ("active", "expected"),
    [
        ([], (0, 0)),
        (days(0), (1, 1)),
        (days(1), (1, 1)),
        (days(2), (0, 1)),
        (days(0, 0, 1, 2), (3, 3)),
        (days(0, 2, 3, 4), (1, 3)),
        (days(1, 2, 9), (2, 2)),
    ],
)
def test_streaks(active: list[date], expected: tuple[int, int]) -> None:
    assert get_streaks(active, TODAY) == expected


@pytest.mark.parametrize(
    ("total", "title"), [(0, "Newcomer"), (49, "Newcomer"), (50, "Explorer"), (9999, "Expert")]
)
def test_titles(total: int, title: str) -> None:
    assert get_title(total) == title


def award(database: Session, username: str, objective: str, points: int) -> None:
    user_id = database.scalars(select(User.id).where(User.username == username)).one()
    database.add(ObjectiveCompletion(user_id=user_id, challenge_id=ID, objective_id=objective))
    database.add(
        ScoreEvent(
            user_id=user_id, challenge_id=ID, source="objective", source_id=objective, points=points
        )
    )
    database.commit()


def badges(client: TestClient) -> set[str]:
    body = client.get("/api/me/achievements").json()
    return {badge["id"] for badge in body["badges"] if badge["earned"]}


def test_new_players_have_no_achievements(signed_in: TestClient) -> None:
    body = signed_in.get("/api/me/achievements").json()

    assert body["title"] == "Newcomer"
    assert (body["next_title"], body["points_to_next"]) == ("Explorer", 50)
    assert (body["current_streak"], body["longest_streak"]) == (0, 0)
    assert badges(signed_in) == set()


def test_badges_follow_progress(signed_in: TestClient, database: Session) -> None:
    database.execute(update(Objective).where(Objective.id == "find-page").values(required=False))
    database.commit()

    award(database, "ada", "find-header", 40)
    earned = {"first-objective", "first-challenge", "unaided", "completionist"}
    assert badges(signed_in) == earned

    award(database, "ada", "find-page", 60)
    assert badges(signed_in) == earned | {"extra-mile"}
    assert signed_in.get("/api/me/achievements").json()["current_streak"] == 1


def test_a_paid_hint_prevents_the_unaided_badge(signed_in: TestClient, database: Session) -> None:
    signed_in.post(f"/api/challenges/{ID}/hints/look-at-headers/reveal")
    award(database, "ada", "find-header", 40)
    award(database, "ada", "find-page", 60)

    assert "first-challenge" in badges(signed_in)
    assert "unaided" not in badges(signed_in)


def test_the_leaderboard_ranks_players_who_made_progress(
    signed_in: TestClient, other_client: TestClient, database: Session
) -> None:
    assert signed_in.get("/api/leaderboard").json() == []

    award(database, "ada", "find-header", 40)
    award(database, "grace", "find-header", 40)
    entries = signed_in.get("/api/leaderboard").json()
    assert [(e["place"], e["username"], e["is_you"]) for e in entries] == [
        (1, "ada", True),
        (1, "grace", False),
    ]

    award(database, "grace", "find-page", 60)
    entries = signed_in.get("/api/leaderboard").json()
    assert [(e["place"], e["username"], e["total"], e["title"]) for e in entries] == [
        (1, "grace", 100, "Explorer"),
        (2, "ada", 40, "Newcomer"),
    ]
    assert entries[0]["completed_challenges"] == 1


def add_second_challenge(challenges: Path) -> None:
    copy = challenges / "beginner/second"
    copy.mkdir()
    for path in (challenges / "beginner/example").rglob("*"):
        target = copy / path.relative_to(challenges / "beginner/example")
        if path.is_dir():
            target.mkdir(exist_ok=True)
        else:
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_text(path.read_text().replace(ID, "beginner-second-001"))


def test_paths_show_progress_and_leave_out_hidden_challenges(
    client: TestClient, database: Session, challenges: Path
) -> None:
    add_second_challenge(challenges)
    (challenges / "paths.yml").write_text(
        "schema_version: 1\npaths:\n"
        f"  - {{id: all, name: All, description: Text, challenges: [beginner-second-001, {ID}]}}\n"
        "  - {id: one, name: One, description: Text, challenges: [beginner-second-001]}\n"
    )
    client.app.state.catalog = sync_catalog(database, challenges)  # type: ignore[attr-defined]
    signed_in = sign_in(client, "ada")
    award(database, "ada", "find-header", 40)
    award(database, "ada", "find-page", 60)

    paths = signed_in.get("/api/paths").json()
    assert [path["id"] for path in paths] == ["all", "one"]
    assert [(c["id"], c["completed"]) for c in paths[0]["challenges"]] == [
        ("beginner-second-001", False),
        (ID, True),
    ]

    database.execute(
        update(Challenge).where(Challenge.id == "beginner-second-001").values(publication=False)
    )
    database.commit()
    paths = signed_in.get("/api/paths").json()
    assert [[c["id"] for c in path["challenges"]] for path in paths] == [[ID]]


def test_players_can_have_several_labs_up_to_their_limit(
    client: TestClient,
    database: Session,
    challenges: Path,
    session_factory: sessionmaker[Session],
    provisioner: Provisioner,
) -> None:
    add_second_challenge(challenges)
    loaded = sync_catalog(database, challenges)
    limits = InstanceLimits(max_active=9, max_per_player=2, labs_port=8481)
    player = sign_in(make_client(session_factory, provisioner, loaded, limits), "ada")
    start = "/api/challenges/{}/instances"

    assert player.post(start.format(ID)).status_code == 202
    same = player.post(start.format(ID))
    assert same.status_code == 409 and "for this challenge" in same.json()["detail"]
    assert player.get("/api/challenges").json()["start_blocker"] is None
    assert player.post(start.format("beginner-second-001")).status_code == 202
    assert len(player.get("/api/instances").json()) == 2
    assert "as many" in player.get("/api/challenges").json()["start_blocker"]


def make_checked(challenges: Path) -> None:
    """Turn the second objective into one that is checked by a command."""
    manifest = challenges / "beginner/example/challenge.yml"
    head, _, _ = manifest.read_text().rpartition("  - objective: find-page")
    head = head.replace("id: find-page\n      type: flag", "id: find-page\n      type: check")
    manifest.write_text(
        head + "  - objective: find-page\n    type: check\n    service: web\n    command: [check]\n"
    )


def test_objectives_can_be_checked_in_the_lab(
    client: TestClient,
    running: str,
    database: Session,
    challenges: Path,
    lab_engine: FakeEngine,
) -> None:
    make_checked(challenges)
    client.app.state.catalog = sync_catalog(database, challenges)  # type: ignore[attr-defined]
    path = f"/api/instances/{running}/objectives"
    assert "first" in client.post(f"{path}/find-page/check").json()["detail"]
    flag = {"flag": "HACKIN{example}"}
    assert client.post(f"{path}/find-header/submit", json=flag).json()["correct"]

    lab_engine.checks["find-page"] = False
    assert client.post(f"{path}/find-page/check").json()["correct"] is False
    lab_engine.down = True
    assert "could not be checked" in client.post(f"{path}/find-page/check").json()["detail"]
    lab_engine.down = False

    # Neither kind of objective accepts the other kind of answer.
    assert client.post(f"{path}/find-page/submit", json=flag).json()["correct"] is False
    assert client.post(f"{path}/find-header/check").json()["correct"] is False

    lab_engine.checks["find-page"] = True
    result = client.post(f"{path}/find-page/check").json()
    assert (result["points_awarded"], result["challenge_completed"]) == (60, True)
    assert client.post(f"{path}/find-page/check").json()["points_awarded"] == 0
