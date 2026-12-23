import hashlib
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import inspect
from sqlalchemy.orm import Session

from hackin_api.catalog import sync_catalog
from hackin_api.models import Base, Challenge

ID = "beginner-example-001"


def manifest(challenges: Path) -> Path:
    return challenges / "beginner/example/challenge.yml"


def replace(path: Path, old: str, new: str) -> None:
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new))


def test_the_list_describes_published_challenges(signed_in: TestClient) -> None:
    body = signed_in.get("/api/challenges").json()

    assert body["start_blocker"] is None
    assert body["challenges"] == [
        {
            "id": ID,
            "name": "Example challenge",
            "category": "web",
            "tags": [],
            "difficulty": "beginner",
            "description": "Find two flags on a small website.",
            "points": 100,
            "estimated_minutes": 15,
            "locked_by": None,
        }
    ]


def test_the_detail_includes_objectives_in_order_and_the_guide(signed_in: TestClient) -> None:
    body = signed_in.get(f"/api/challenges/{ID}").json()

    assert [objective["id"] for objective in body["objectives"]] == ["find-header", "find-page"]
    assert body["prerequisites"] == ["Basic command line use"]
    assert body["guide"].startswith("# Example challenge")


def test_responses_reveal_no_hints_or_validation_data(signed_in: TestClient) -> None:
    text = signed_in.get(f"/api/challenges/{ID}").text + signed_in.get("/api/challenges").text

    assert "Ask curl" not in text
    assert "sha256" not in text and "validation" not in text
    assert hashlib.sha256(b"HACKIN{example}").hexdigest() not in text


def test_validation_data_is_not_stored(client: TestClient, database: Session) -> None:
    challenge = database.get_one(Challenge, ID)
    rows = [challenge, *challenge.objectives, *challenge.hints]
    values = [str(getattr(row, c.key)) for row in rows for c in inspect(row).mapper.column_attrs]

    assert not any(hashlib.sha256(b"HACKIN{example}").hexdigest() in value for value in values)
    assert "validation" not in Base.metadata.tables["challenges"].columns


def test_unknown_challenges_are_not_found(signed_in: TestClient) -> None:
    assert signed_in.get("/api/challenges/nope").status_code == 404


@pytest.mark.parametrize("change", ["unpublish", "break", "remove"])
def test_challenges_are_hidden_when_unpublished_invalid_or_removed(
    signed_in: TestClient, database: Session, challenges: Path, change: str
) -> None:
    if change == "unpublish":
        replace(manifest(challenges), "published: true", "published: false")
    elif change == "break":
        replace(manifest(challenges), "points: 100", "points: 1")
    else:
        shutil.rmtree(challenges / "beginner/example")

    sync_catalog(database, challenges)

    assert signed_in.get("/api/challenges").json()["challenges"] == []
    assert signed_in.get(f"/api/challenges/{ID}").status_code == 404


def test_syncing_again_updates_content_and_drops_removed_hints(
    signed_in: TestClient, database: Session, challenges: Path
) -> None:
    replace(manifest(challenges), "name: Example challenge", "name: Renamed")
    text = manifest(challenges).read_text()
    start, end = text.index("hints:"), text.index("deployment:")
    manifest(challenges).write_text(text[:start] + "hints: []\n\n" + text[end:])

    sync_catalog(database, challenges)
    sync_catalog(database, challenges)

    body = signed_in.get(f"/api/challenges/{ID}").json()
    assert (body["name"], body["hints"], len(body["objectives"])) == ("Renamed", [], 2)
