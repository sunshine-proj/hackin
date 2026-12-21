from fastapi.testclient import TestClient

from hackin_engine.main import build_app


def test_health() -> None:
    response = TestClient(build_app()).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
