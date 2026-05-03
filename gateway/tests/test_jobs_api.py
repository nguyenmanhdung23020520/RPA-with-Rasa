from fastapi.testclient import TestClient

from gateway.main import app

client = TestClient(app)


def test_root_returns_service_info() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["service"] == "Automation Gateway"
    assert response.json()["status"] == "running"


def test_healthz_returns_ok() -> None:
    response = client.get("/healthz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["database"] == "data\\processed\\workflow.db" or body["database"] == "data/processed/workflow.db"
