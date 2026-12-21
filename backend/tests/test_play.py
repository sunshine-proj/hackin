from collections.abc import Callable
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from labs import START
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from hackin_api import play
from hackin_api.catalog import sync_catalog
from hackin_api.models import (
    Challenge,
    Instance,
    ObjectiveCompletion,
    Role,
    ScoreEvent,
    Submission,
    User,
    utc_now,
)
from hackin_api.supervisor import Supervisor

CHALLENGE = "/api/challenges/beginner-example-001"
HINT = f"{CHALLENGE}/hints/look-at-headers/reveal"
FIRST, SECOND = "find-header", "find-page"
FLAGS = {FIRST: "HACKIN{example}", SECOND: "HACKIN{second}"}

Submit = Callable[..., Any]


@pytest.fixture
def submit(signed_in: TestClient, running: str) -> Submit:
    def send(objective: str, flag: str | None = None, status: int = 200) -> Any:  # noqa: ANN401
        response = signed_in.post(
            f"/api/instances/{running}/objectives/{objective}/submit",
            json={"flag": FLAGS[objective] if flag is None else flag},
        )
        assert response.status_code == status, response.text
        return response.json()

    return send


def total(client: TestClient) -> int:
    return int(client.get("/api/me/score").json()["total"])


def test_correct_flags_award_points_and_complete_the_challenge(
    signed_in: TestClient, submit: Submit
) -> None:
    assert submit(FIRST) == {
        "correct": True,
        "points_awarded": 40,
        "challenge_completed": False,
    }
    assert submit(SECOND, "  HACKIN{second}\n") == {
        "correct": True,
        "points_awarded": 60,
        "challenge_completed": True,
    }

    assert signed_in.get("/api/me/score").json() == {"total": 100, "completed_challenges": 1}
    assert signed_in.get("/api/me/progress").json() == [
        {
            "challenge_id": "beginner-example-001",
            "name": "Example challenge",
            "score": 100,
            "points": 100,
            "objectives_completed": 2,
            "objectives_total": 2,
            "completed": True,
        }
    ]
    assert signed_in.get("/api/challenges").json()["completed_ids"] == ["beginner-example-001"]
    assert signed_in.get(CHALLENGE).json()["completed"] is True


def test_incorrect_flags_award_nothing_but_are_recorded(
    signed_in: TestClient, submit: Submit, database: Session
) -> None:
    result = submit(FIRST, "HACKIN{wrong}")

    assert result == {"correct": False, "points_awarded": 0, "challenge_completed": False}
    assert total(signed_in) == 0
    submission = database.scalars(select(Submission)).one()
    assert submission.correct is False
    assert submission.flag_hash and "wrong" not in submission.flag_hash


def test_a_flag_only_counts_for_its_own_objective(submit: Submit) -> None:
    assert submit(FIRST, FLAGS[SECOND])["correct"] is False


@pytest.mark.parametrize("flag", ["", "   ", "example", "HACKIN{}", "HACKIN{a b}", "x" * 200])
def test_malformed_flags_are_explained(submit: Submit, database: Session, flag: str) -> None:
    assert submit(FIRST, flag, status=422)["detail"] == "A flag looks like HACKIN{...}."
    assert database.scalar(select(func.count()).select_from(Submission)) == 0


def test_oversized_flags_are_refused(submit: Submit) -> None:
    submit(FIRST, "x" * 201, status=422)


def test_repeated_correct_flags_award_points_once(signed_in: TestClient, submit: Submit) -> None:
    submit(FIRST)

    assert submit(FIRST) == {"correct": True, "points_awarded": 0, "challenge_completed": False}
    assert total(signed_in) == 40


def test_solving_again_in_a_new_lab_awards_nothing(
    signed_in: TestClient, submit: Submit, running: str, supervisor: Supervisor
) -> None:
    submit(FIRST)
    signed_in.post(f"/api/instances/{running}/stop")
    supervisor.tick()
    second = signed_in.post(START).json()["id"]
    supervisor.tick()

    path = f"/api/instances/{second}/objectives/{FIRST}/submit"
    assert signed_in.post(path, json={"flag": FLAGS[FIRST]}).json()["points_awarded"] == 0
    assert total(signed_in) == 40


def test_simultaneous_submissions_award_points_once(
    signed_in: TestClient, submit: Submit, monkeypatch: pytest.MonkeyPatch
) -> None:
    submit(FIRST)
    original = play.completed_objectives
    stale_reads: list[dict[str, Any]] = [{}]

    def read(*arguments: Any) -> dict[str, Any]:  # noqa: ANN401
        return stale_reads.pop() if stale_reads else original(*arguments)

    # The first read misses the completion, as if another request were saving it.
    monkeypatch.setattr(play, "completed_objectives", read)

    assert submit(FIRST)["points_awarded"] == 0
    assert stale_reads == []
    assert total(signed_in) == 40


def test_a_failed_award_saves_nothing(
    submit: Submit, database: Session, signed_in: TestClient
) -> None:
    user_id = database.scalars(select(User.id)).one()
    # A conflicting ledger entry makes the award fail after the completion was added.
    database.add(
        ScoreEvent(
            user_id=user_id,
            challenge_id="beginner-example-001",
            source="objective",
            source_id=FIRST,
            points=1,
        )
    )
    database.commit()

    with pytest.raises(IntegrityError):
        submit(FIRST)

    assert database.scalars(select(ObjectiveCompletion)).all() == []
    assert database.scalars(select(Submission)).all() == []
    assert total(signed_in) == 1


def test_ordered_objectives_must_be_completed_in_order(
    signed_in: TestClient, submit: Submit, database: Session
) -> None:
    def blockers() -> list[str | None]:
        return [o["blocked_by"] for o in signed_in.get(CHALLENGE).json()["objectives"]]

    assert blockers() == [None, "Find the header"]
    assert submit(SECOND, status=409)["detail"] == "Complete “Find the header” first."
    assert database.scalars(select(Submission)).all() == []

    submit(FIRST)
    assert blockers() == [None, None]
    assert submit(SECOND)["correct"] is True


def test_unordered_objectives_can_be_completed_in_any_order(
    submit: Submit, database: Session
) -> None:
    database.execute(update(Challenge).values(objectives_ordered=False))
    database.commit()

    assert submit(SECOND)["points_awarded"] == 60


def test_flags_need_a_running_lab(
    signed_in: TestClient, submit: Submit, running: str, database: Session
) -> None:
    database.execute(update(Instance).values(expires_at=utc_now() - timedelta(seconds=1)))
    database.commit()
    assert "must be running" in submit(FIRST, status=409)["detail"]

    signed_in.post(f"/api/instances/{running}/stop")
    assert "must be running" in submit(FIRST, status=409)["detail"]
    assert total(signed_in) == 0


def test_a_lab_of_an_older_version_must_be_reset(
    signed_in: TestClient,
    submit: Submit,
    running: str,
    database: Session,
    supervisor: Supervisor,
) -> None:
    database.execute(update(Challenge).values(content_version=2))
    database.commit()
    assert "Reset the lab" in submit(FIRST, status=409)["detail"]

    signed_in.post(f"/api/instances/{running}/reset")
    supervisor.tick()
    assert submit(FIRST)["correct"] is True


def test_players_cannot_submit_in_other_players_labs(
    other_client: TestClient, running: str, database: Session
) -> None:
    path = f"/api/instances/{running}/objectives/{FIRST}/submit"
    assert other_client.post(path, json={"flag": FLAGS[FIRST]}).status_code == 404

    database.execute(update(User).where(User.username == "grace").values(role=Role.ADMIN))
    database.commit()
    assert other_client.post(path, json={"flag": FLAGS[FIRST]}).status_code == 404


def test_unknown_objectives_are_not_found(signed_in: TestClient, running: str) -> None:
    path = f"/api/instances/{running}/objectives/nope/submit"

    assert signed_in.post(path, json={"flag": FLAGS[FIRST]}).status_code == 404


def test_submissions_are_rate_limited(submit: Submit) -> None:
    for _ in range(10):
        submit(FIRST, "HACKIN{wrong}")

    assert "Too many attempts" in submit(FIRST, status=429)["detail"]


def test_hints_cost_points_once(signed_in: TestClient, submit: Submit) -> None:
    before = signed_in.get(CHALLENGE).json()["hints"]
    assert before == [{"id": "look-at-headers", "objective_id": FIRST, "cost": 10, "text": None}]

    for _ in range(2):
        assert signed_in.post(HINT).status_code == 204

    assert "Ask curl" in signed_in.get(CHALLENGE).json()["hints"][0]["text"]
    assert total(signed_in) == 0, "a score is never negative"
    submit(FIRST)
    assert total(signed_in) == 30


def test_a_hint_is_free_after_its_objective(signed_in: TestClient, submit: Submit) -> None:
    submit(FIRST)

    assert signed_in.get(CHALLENGE).json()["hints"][0]["cost"] == 0
    signed_in.post(HINT)
    assert total(signed_in) == 40


def test_unknown_hints_are_not_found(signed_in: TestClient) -> None:
    assert signed_in.post(HINT.replace("look-at-headers", "nope")).status_code == 404


def test_progress_is_separate_for_each_player(
    signed_in: TestClient, other_client: TestClient, submit: Submit
) -> None:
    submit(FIRST)
    signed_in.post(HINT)

    assert other_client.get("/api/me/progress").json() == []
    assert total(other_client) == 0
    body = other_client.get(CHALLENGE).json()
    assert body["hints"][0]["text"] is None
    assert not any(objective["completed"] for objective in body["objectives"])


def test_progress_survives_changes_to_the_challenge(
    signed_in: TestClient, submit: Submit, database: Session, challenges: Path
) -> None:
    submit(FIRST)
    manifest = challenges / "beginner/example/challenge.yml"
    text = manifest.read_text().replace("published: true", "published: false")
    manifest.write_text(text.replace("find-header", "renamed-objective"))

    sync_catalog(database, challenges)

    [progress] = signed_in.get("/api/me/progress").json()
    assert (progress["score"], progress["objectives_completed"]) == (40, 0)
