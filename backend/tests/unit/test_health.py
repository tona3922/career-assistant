from fastapi.testclient import TestClient


def test_live_does_not_need_the_database(client_without_db: TestClient) -> None:
    response = client_without_db.get("/api/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_returns_503_when_the_database_is_down(
    client_without_db: TestClient,
) -> None:
    response = client_without_db.get("/api/health/ready")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "service_unavailable"
