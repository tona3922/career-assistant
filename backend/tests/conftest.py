import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.db import build_engine, get_session
from app.main import create_app
from app.modules.identity import service as identity_service
from app.modules.identity.models import User

EMAIL = "dev@example.com"
PASSWORD = "correct horse battery"

BACKEND_DIR = Path(__file__).resolve().parents[1]

# Nothing listens on port 1, so this stands in for "database is down".
UNREACHABLE_DATABASE = "postgresql+psycopg://nobody@127.0.0.1:1/none"


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers", "integration: needs a real PostgreSQL (TEST_DATABASE_URL)"
    )


def make_settings(database_url: str) -> Settings:
    return Settings.model_validate(
        {
            "environment": "test",
            "database_url": database_url,
            # Settings also reads the real .env. Tests must never reach real Jira.
            "jira_site_url": None,
            "jira_cloud_id": None,
            "jira_email": None,
            "jira_api_token": None,
        }
    )


@pytest.fixture
def app_without_db() -> FastAPI:
    return create_app(make_settings(UNREACHABLE_DATABASE))


@pytest.fixture
def client_without_db(app_without_db: FastAPI) -> Iterator[TestClient]:
    with TestClient(app_without_db, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture(scope="session")
def test_engine() -> Iterator[Engine]:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not set")
    if not (make_url(url).database or "").endswith("_test"):
        pytest.fail("TEST_DATABASE_URL must name a database ending in _test")

    engine = build_engine(make_settings(url))
    with engine.connect() as connection:
        config = Config(BACKEND_DIR / "alembic.ini")
        config.attributes["connection"] = connection
        command.upgrade(config, "head")
    yield engine
    engine.dispose()


@pytest.fixture
def session(test_engine: Engine) -> Iterator[Session]:
    """A session whose commits are undone after the test."""
    with test_engine.connect() as connection:
        transaction = connection.begin()
        with Session(
            connection,
            expire_on_commit=False,
            join_transaction_mode="create_savepoint",
        ) as session:
            yield session
        transaction.rollback()


@pytest.fixture
def client(test_engine: Engine, session: Session) -> Iterator[TestClient]:
    url = test_engine.url.render_as_string(hide_password=False)
    app = create_app(make_settings(url))
    app.dependency_overrides[get_session] = lambda: session
    with TestClient(app) as client:
        yield client


@pytest.fixture
def user(session: Session) -> User:
    return identity_service.create_user(session, EMAIL, PASSWORD)


@pytest.fixture
def signed_in(client: TestClient, session: Session, user: User) -> TestClient:
    _, token = identity_service.log_in(session, EMAIL, PASSWORD)
    client.cookies.set("session", token)
    return client
