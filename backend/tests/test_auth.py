from datetime import timedelta

import pytest
from conftest import PASSWORD
from fastapi.routing import APIRoute
from fastapi.testclient import TestClient
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from hackin_api import routes
from hackin_api.models import Role, User, UserSession, utc_now
from hackin_api.users import AccountError, create_user, set_password


def sign_in(client: TestClient, username: str = "ada", password: str = PASSWORD) -> int:
    body = {"username": username, "password": password}
    return int(client.post("/api/session", json=body).status_code)


def test_signing_in_sets_a_protected_cookie(client: TestClient) -> None:
    response = client.post("/api/session", json={"username": "Ada", "password": PASSWORD})

    assert response.json() == {"username": "ada", "role": "player"}
    cookie = response.headers["set-cookie"]
    assert "HttpOnly" in cookie and "SameSite=strict" in cookie
    assert client.get("/api/session").json() == {"username": "ada", "role": "player"}


@pytest.mark.parametrize(("username", "password"), [("ada", "wrong"), ("nobody", PASSWORD)])
def test_wrong_credentials_get_the_same_answer(
    client: TestClient, username: str, password: str
) -> None:
    response = client.post("/api/session", json={"username": username, "password": password})

    assert response.status_code == 401
    assert response.json() == {"detail": "Wrong username or password."}


def test_every_protected_route_requires_a_session(client: TestClient) -> None:
    checked = 0
    for route in routes.protected.routes:
        assert isinstance(route, APIRoute)
        for method in route.methods or ():
            path = route.path.replace("{challenge_id}", "beginner-example-001")
            path = path.replace("{instance_id}", "0" * 16).replace("{hint_id}", "x")
            path = path.replace("{objective_id}", "x")
            assert client.request(method, path).status_code == 401, f"{method} {path}"
            checked += 1
    assert checked >= 17


def test_only_signing_in_is_public() -> None:
    public = [(r.path, r.methods) for r in routes.public.routes if isinstance(r, APIRoute)]
    assert public == [("/api/session", {"POST"})]


def test_a_forged_token_is_rejected(client: TestClient) -> None:
    client.cookies.set("hackin_session", "forged", path="/api")

    assert client.get("/api/session").status_code == 401


def test_signing_out_invalidates_the_token(signed_in: TestClient) -> None:
    token = signed_in.cookies["hackin_session"]

    assert signed_in.delete("/api/session").status_code == 204

    signed_in.cookies.set("hackin_session", token, path="/api")
    assert signed_in.get("/api/session").status_code == 401


def test_expired_sessions_are_rejected(signed_in: TestClient, database: Session) -> None:
    database.execute(update(UserSession).values(expires_at=utc_now() - timedelta(seconds=1)))
    database.commit()

    assert signed_in.get("/api/session").status_code == 401


def test_the_token_is_not_stored(signed_in: TestClient, database: Session) -> None:
    stored = database.scalars(select(UserSession.token_hash)).one()

    assert stored != signed_in.cookies["hackin_session"].encode()


def test_repeated_failures_block_an_account_but_not_others(
    client: TestClient, database: Session
) -> None:
    create_user(database, "grace", PASSWORD, Role.PLAYER)

    assert [sign_in(client, password="wrong") for _ in range(6)] == [401] * 5 + [429]
    assert sign_in(client) == 429
    assert sign_in(client, "grace") == 200


def test_a_successful_sign_in_resets_the_account_limit(client: TestClient) -> None:
    for _ in range(2):
        assert [sign_in(client, password="wrong") for _ in range(4)] == [401] * 4
        assert sign_in(client) == 200


def test_cross_origin_changes_are_blocked(signed_in: TestClient) -> None:
    for origin in ("http://testserver:9000", "http://evil.example", "null"):
        response = signed_in.delete("/api/session", headers={"Origin": origin})
        assert response.status_code == 403

    same = signed_in.delete("/api/session", headers={"Origin": "http://testserver"})
    assert same.status_code == 204


def test_passwords_are_hashed_and_changing_one_ends_sessions(
    signed_in: TestClient, database: Session
) -> None:
    assert database.scalars(select(User.password_hash)).one().startswith("$argon2id$")

    set_password(database, "ada", "another long password")

    assert signed_in.get("/api/session").status_code == 401
    assert sign_in(signed_in, password="another long password") == 200


@pytest.mark.parametrize(
    ("username", "password"),
    [
        ("ada", PASSWORD),
        ("ADA", PASSWORD),
        ("bad name", PASSWORD),
        ("", PASSWORD),
        ("bob", "short"),
    ],
)
def test_invalid_accounts_are_refused(
    client: TestClient, database: Session, username: str, password: str
) -> None:
    with pytest.raises(AccountError):
        create_user(database, username, password, Role.PLAYER)
