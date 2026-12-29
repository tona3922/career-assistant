import pytest
from fastapi.testclient import TestClient


@pytest.mark.integration
def test_ready_reaches_the_database(client: TestClient) -> None:
    response = client.get("/api/health/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
