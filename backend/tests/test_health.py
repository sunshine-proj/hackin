import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from hackin_api.health import provisioner_check
from hackin_api.main import build_app


def passing() -> None:
    return None


def failing() -> None:
    raise RuntimeError("password=hunter2 host=/srv/private")


def test_health_is_ok_when_every_component_is_ok() -> None:
    client = TestClient(build_app({"database": passing, "provisioner": passing}, sessionmaker()))

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "components": {"database": "ok", "provisioner": "ok"},
    }


def test_health_reports_the_failing_component_without_details() -> None:
    client = TestClient(build_app({"database": failing, "provisioner": passing}, sessionmaker()))

    response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "components": {"database": "unavailable", "provisioner": "ok"},
    }
    assert "hunter2" not in response.text


def test_liveness_does_not_depend_on_other_services() -> None:
    client = TestClient(build_app({"database": failing}, sessionmaker()))

    assert client.get("/api/health/live").status_code == 200


def test_provisioner_check_fails_on_an_error_response() -> None:
    transport = httpx.MockTransport(lambda _request: httpx.Response(500))
    client = httpx.Client(base_url="http://engine", transport=transport)

    with pytest.raises(httpx.HTTPStatusError):
        provisioner_check(client)()
