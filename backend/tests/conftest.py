import asyncio
import os
import shutil
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, StaticPool, create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from websockets.exceptions import ConnectionClosedOK

from hackin_api.catalog import LoadedCatalog, sync_catalog
from hackin_api.instances import InstanceLimits
from hackin_api.main import build_app
from hackin_api.models import Base, Role
from hackin_api.provisioner import Provisioner
from hackin_api.users import create_user

pytest_plugins = ["labs"]

EXAMPLES = Path(__file__).parents[2] / "challenge-schema/tests/fixtures/challenges"
PASSWORD = "correct horse battery"
LIMITS = InstanceLimits(max_active=2, max_per_player=1, labs_port=8481)


class EchoTerminal:
    """Stands in for a terminal of the provisioning service. "exit" ends it."""

    def __init__(self) -> None:
        self._output: asyncio.Queue[bytes] = asyncio.Queue()

    async def send(self, message: str | bytes, /) -> None:
        data = message if isinstance(message, bytes) else message.encode()
        await self._output.put(data)

    async def recv(self) -> bytes:
        data = await self._output.get()
        if data == b"exit":
            raise ConnectionClosedOK(None, None)
        return b"echo " + data


@asynccontextmanager
async def fake_terminal(instance_id: str) -> AsyncIterator[EchoTerminal]:
    yield EchoTerminal()


def make_client(
    session_factory: sessionmaker[Session],
    provisioner: Provisioner,
    loaded: LoadedCatalog | None = None,
    limits: InstanceLimits = LIMITS,
) -> TestClient:
    app = build_app(
        {}, session_factory, limits, loaded or LoadedCatalog(), fake_terminal, provisioner
    )
    return TestClient(app)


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
    session_factory: sessionmaker[Session],
    database: Session,
    challenges: Path,
    provisioner: Provisioner,
) -> TestClient:
    """A signed-out client for an API with one user and the example challenge."""
    create_user(database, "ada", PASSWORD, Role.PLAYER)
    loaded = sync_catalog(database, challenges)
    return make_client(session_factory, provisioner, loaded)


@pytest.fixture
def signed_in(client: TestClient) -> TestClient:
    return sign_in(client, "ada")
