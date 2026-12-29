import os
from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

# Nothing listens on port 1, so this stands in for "database is down".
UNREACHABLE_DATABASE = "postgresql+psycopg://nobody@127.0.0.1:1/none"


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers", "integration: needs a real PostgreSQL (TEST_DATABASE_URL)"
    )


def make_settings(database_url: str) -> Settings:
    return Settings.model_validate(
        {"environment": "test", "database_url": database_url}
    )


@pytest.fixture
def app_without_db() -> FastAPI:
    return create_app(make_settings(UNREACHABLE_DATABASE))


@pytest.fixture
def client_without_db(app_without_db: FastAPI) -> Iterator[TestClient]:
    with TestClient(app_without_db, raise_server_exceptions=False) as client:
        yield client


@pytest.fixture
def client() -> Iterator[TestClient]:
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not set")
    with TestClient(create_app(make_settings(url))) as client:
        yield client
