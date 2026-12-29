from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from app.core.errors import NotFoundError


class Credentials(BaseModel):
    pin: int


def test_app_error_uses_the_shared_format(
    app_without_db: FastAPI, client_without_db: TestClient
) -> None:
    @app_without_db.get("/missing-goal")
    def missing_goal() -> None:
        raise NotFoundError("Goal not found.")

    response = client_without_db.get("/missing-goal")

    assert response.status_code == 404
    assert response.json() == {
        "error": {
            "code": "not_found",
            "message": "Goal not found.",
            "details": [],
            "request_id": response.headers["X-Request-ID"],
        }
    }


def test_unknown_route_uses_the_shared_format(client_without_db: TestClient) -> None:
    response = client_without_db.get("/nope")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "http_error"


def test_validation_error_names_the_field_but_not_the_input(
    app_without_db: FastAPI, client_without_db: TestClient
) -> None:
    @app_without_db.post("/credentials")
    def credentials(body: Credentials) -> None: ...

    response = client_without_db.post("/credentials", json={"pin": "my-secret"})

    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == ["body", "pin"]
    assert "my-secret" not in response.text


def test_unexpected_error_hides_internal_details(
    app_without_db: FastAPI, client_without_db: TestClient
) -> None:
    @app_without_db.get("/boom")
    def boom() -> None:
        raise RuntimeError("internal detail")

    response = client_without_db.get("/boom")

    assert response.status_code == 500
    error = response.json()["error"]
    assert error["code"] == "internal_error"
    assert error["request_id"] == response.headers["X-Request-ID"]
    assert "internal detail" not in response.text
