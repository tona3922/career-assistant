from typing import Any

import pytest
from pydantic import ValidationError

from app.core.config import Settings


@pytest.mark.parametrize(
    "url", ["not a url", "sqlite:///x.db", "postgresql://u:hunter2@localhost/db"]
)
def test_rejects_unusable_database_urls(url: str) -> None:
    with pytest.raises(ValidationError) as error:
        Settings.model_validate({"database_url": url})
    assert "hunter2" not in str(error.value)


def test_database_password_is_hidden_when_printed() -> None:
    settings = Settings.model_validate(
        {"database_url": "postgresql+psycopg://u:hunter2@localhost/db"}
    )
    assert "hunter2" not in repr(settings)


JIRA: dict[str, Any] = {
    "database_url": "postgresql+psycopg://u:p@localhost/db",
    "jira_site_url": "https://example.atlassian.net/",
    "jira_cloud_id": "11111111-2222-3333-4444-555555555555",
    "jira_email": "dev@example.com",
    "jira_api_token": "hunter2",
}


def test_jira_settings() -> None:
    settings = Settings.model_validate(JIRA)
    assert settings.jira
    assert settings.jira.site_url == "https://example.atlassian.net"
    assert "hunter2" not in repr(settings) + repr(settings.jira)


def test_jira_is_off_without_settings() -> None:
    off = {key: None for key in JIRA if key.startswith("jira")}
    assert Settings.model_validate(JIRA | off).jira is None


@pytest.mark.parametrize(
    "change",
    [
        {"jira_api_token": None},
        {"jira_email": ""},
        {"jira_cloud_id": "not an id"},
        {"jira_site_url": "http://example.atlassian.net"},
        {"jira_site_url": "https://jira.example.com"},
        {"jira_site_url": "https://example.atlassian.net.evil.com"},
    ],
)
def test_rejects_incomplete_or_wrong_jira_settings(change: dict[str, Any]) -> None:
    with pytest.raises(ValidationError) as error:
        Settings.model_validate(JIRA | change)
    assert "hunter2" not in str(error.value)
