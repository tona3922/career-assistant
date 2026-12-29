from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.core.errors import ConflictError
from app.main import create_app
from app.modules.identity import service
from app.modules.identity.models import User, UserSession
from tests.conftest import make_settings

pytestmark = pytest.mark.integration

EMAIL = "dev@example.com"
PASSWORD = "correct horse battery"


@pytest.fixture
def user(session: Session) -> User:
    return service.create_user(session, EMAIL, PASSWORD)


def log_in(client: TestClient, email: str = EMAIL, password: str = PASSWORD) -> int:
    response = client.post(
        "/api/auth/login", json={"email": email, "password": password}
    )
    return response.status_code


def test_login_me_logout(client: TestClient, user: User) -> None:
    response = client.post(
        "/api/auth/login", json={"email": EMAIL, "password": PASSWORD}
    )
    assert response.status_code == 200
    assert response.json() == {"id": str(user.id), "email": EMAIL}
    cookie = response.headers["set-cookie"]
    assert "HttpOnly" in cookie
    assert "SameSite=lax" in cookie

    assert client.get("/api/auth/me").json()["email"] == EMAIL

    token = client.cookies["session"]
    assert client.post("/api/auth/logout").status_code == 204
    assert "session" not in client.cookies

    # The server forgets the session too, so a copied cookie is useless.
    client.cookies.set("session", token)
    assert client.get("/api/auth/me").status_code == 401


def test_login_ignores_email_case(client: TestClient, user: User) -> None:
    assert log_in(client, email="DEV@Example.com") == 200


def test_wrong_email_and_wrong_password_look_the_same(
    client: TestClient, user: User
) -> None:
    errors = []
    for email, password in [(EMAIL, "wrong"), ("nobody@example.com", PASSWORD)]:
        response = client.post(
            "/api/auth/login", json={"email": email, "password": password}
        )
        assert response.status_code == 401
        assert "set-cookie" not in response.headers
        error = response.json()["error"]
        errors.append((error["code"], error["message"]))
    assert errors[0] == errors[1]
    assert errors[0][0] == "invalid_credentials"


@pytest.mark.parametrize("token", [None, "made-up"])
def test_me_requires_a_valid_session(client: TestClient, token: str | None) -> None:
    if token:
        client.cookies.set("session", token)
    response = client.get("/api/auth/me")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "not_authenticated"


def test_expired_session_is_rejected(
    client: TestClient, session: Session, user: User
) -> None:
    assert log_in(client) == 200
    session.execute(
        update(UserSession).values(expires_at=datetime.now(UTC) - timedelta(seconds=1))
    )
    assert client.get("/api/auth/me").status_code == 401


def test_only_the_token_hash_is_stored(
    client: TestClient, session: Session, user: User
) -> None:
    log_in(client)
    stored = session.scalars(select(UserSession.token_hash)).one()
    assert client.cookies["session"].encode() not in stored


def test_logout_without_a_session_succeeds(client: TestClient) -> None:
    assert client.post("/api/auth/logout").status_code == 204


def test_login_rejects_non_json_bodies(client: TestClient, user: User) -> None:
    # Another website can send text/plain without the browser asking first.
    response = client.post(
        "/api/auth/login",
        content=f'{{"email": "{EMAIL}", "password": "{PASSWORD}"}}',
        headers={"Content-Type": "text/plain"},
    )
    assert response.status_code == 422


def test_cookie_is_secure_in_production(session: Session, user: User) -> None:
    url = "postgresql+psycopg://unused@localhost/unused"
    settings = make_settings(url).model_copy(update={"environment": "production"})
    app = create_app(settings)
    app.dependency_overrides[get_session] = lambda: session
    response = TestClient(app).post(
        "/api/auth/login", json={"email": EMAIL, "password": PASSWORD}
    )
    assert "Secure" in response.headers["set-cookie"]


def test_duplicate_email_is_rejected(session: Session, user: User) -> None:
    with pytest.raises(ConflictError):
        service.create_user(session, EMAIL.upper(), PASSWORD)


@pytest.mark.parametrize("password", ["x" * 11, "x" * 129])
def test_password_length_is_enforced(session: Session, password: str) -> None:
    with pytest.raises(service.InvalidPasswordError):
        service.create_user(session, EMAIL, password)


def test_changing_the_password_signs_out_every_browser(
    client: TestClient, session: Session, user: User
) -> None:
    log_in(client)
    service.set_password(session, EMAIL, "a brand new password")

    assert session.scalar(select(func.count()).select_from(UserSession)) == 0
    assert client.get("/api/auth/me").status_code == 401
    assert log_in(client) == 401
    assert log_in(client, password="a brand new password") == 200
