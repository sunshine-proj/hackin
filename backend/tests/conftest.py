import os
import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, StaticPool, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from hackin_api.catalog import sync_catalog
from hackin_api.instances import InstanceLimits
from hackin_api.main import build_app
from hackin_api.models import Base, Role
from hackin_api.users import create_user

pytest_plugins = ["labs"]

EXAMPLES = Path(__file__).parents[2] / "challenge-schema/tests/fixtures/challenges"
PASSWORD = "correct horse battery"
LIMITS = InstanceLimits(max_active=2, labs_port=8481)


def sign_in(client: TestClient, username: str) -> TestClient:
    response = client.post("/api/session", json={"username": username, "password": PASSWORD})
    assert response.status_code == 200
    return client


@pytest.fixture
def engine() -> Iterator[Engine]:
    """An empty database: SQLite by default, or HACKIN_TEST_DATABASE_URL as in CI.

    Tables in the configured database are dropped after each test.
    """
    url = os.environ.get("HACKIN_TEST_DATABASE_URL")
    if url:
        engine = create_engine(url)
    else:
        engine = create_engine(
            "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
        )
        event.listen(engine, "connect", lambda db, _: db.execute("PRAGMA foreign_keys=ON"))
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(engine)


@pytest.fixture
def database(session_factory: sessionmaker[Session]) -> Iterator[Session]:
    with session_factory() as session:
        yield session


@pytest.fixture
def challenges(tmp_path: Path) -> Path:
    """A writable challenge directory containing the example challenge."""
    return Path(shutil.copytree(EXAMPLES, tmp_path / "challenges"))


@pytest.fixture
def client(
    session_factory: sessionmaker[Session], database: Session, challenges: Path
) -> TestClient:
    """A signed-out client for an API with one user and the example challenge."""
    create_user(database, "ada", PASSWORD, Role.PLAYER)
    validators = sync_catalog(database, challenges)
    return TestClient(build_app({}, session_factory, LIMITS, validators))


@pytest.fixture
def signed_in(client: TestClient) -> TestClient:
    return sign_in(client, "ada")
