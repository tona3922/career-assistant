from base64 import b64decode
from collections.abc import Iterator
from typing import Any
from uuid import UUID

import httpx
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from app.core.config import JiraConfig
from app.modules.jira.client import JiraClient
from app.modules.jira.router import get_jira_client
from tests.conftest import make_settings

pytestmark = pytest.mark.integration

CONFIG = JiraConfig(
    site_url="https://example.atlassian.net",
    cloud_id=UUID("11111111-2222-3333-4444-555555555555"),
    email="dev@example.com",
    api_token=SecretStr("jira-test-token"),
)
API = f"/ex/jira/{CONFIG.cloud_id}/rest/api/3"


class FakeJira:
    """Answers like Jira and remembers what it was asked."""

    def __init__(self) -> None:
        self.search: httpx.Response | Exception = httpx.Response(
            200, json={"issues": []}
        )
        self.myself = httpx.Response(200, json={"accountId": "1"})
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        if request.url.path == f"{API}/myself":
            return self.myself
        assert request.url.path == f"{API}/search/jql"
        if isinstance(self.search, Exception):
            raise self.search
        return self.search

    def has(self, *issues: dict[str, Any], **extra: Any) -> None:
        self.search = httpx.Response(200, json={"issues": list(issues), **extra})


@pytest.fixture
def jira(client: TestClient) -> FakeJira:
    fake = FakeJira()

    def fake_client() -> Iterator[JiraClient]:
        jira_client = JiraClient(CONFIG, httpx.MockTransport(fake))
        yield jira_client
        jira_client.close()

    app = client.app
    assert isinstance(app, FastAPI)
    app.dependency_overrides[get_jira_client] = fake_client
    return fake


def issue(key: str, **changes: Any) -> dict[str, Any]:
    fields: dict[str, Any] = {
        "summary": f"Title of {key}",
        "status": {"name": "To Do", "statusCategory": {"key": "new"}},
        "project": {"name": "Example"},
        "issuetype": {"name": "Task"},
        "priority": {"name": "High"},
        "duedate": None,
    }
    return {"key": key, "fields": fields | changes}


def test_requires_login(client: TestClient, jira: FakeJira) -> None:
    assert client.get("/api/jira/tasks").status_code == 401
    assert jira.requests == []


def test_lists_tasks(signed_in: TestClient, jira: FakeJira) -> None:
    jira.has(
        issue(
            "ABC-1",
            status={"name": "In Review", "statusCategory": {"key": "indeterminate"}},
            duedate="2027-01-08",
        ),
        issue("ABC-2", priority=None),
    )
    response = signed_in.get("/api/jira/tasks")
    assert response.status_code == 200
    body = response.json()
    assert body["has_more"] is False
    assert body["tasks"][0] == {
        "key": "ABC-1",
        "title": "Title of ABC-1",
        "url": "https://example.atlassian.net/browse/ABC-1",
        "project": "Example",
        "type": "Task",
        "priority": "High",
        "status": "In Review",
        "status_category": "in_progress",
        "due_on": "2027-01-08",
    }
    assert body["tasks"][1]["priority"] is None
    assert body["tasks"][1]["status_category"] == "todo"


def test_asks_only_for_open_tasks_of_this_user(
    signed_in: TestClient, jira: FakeJira
) -> None:
    jira.has(issue("ABC-1"))
    signed_in.get("/api/jira/tasks")

    [request] = jira.requests
    assert request.method == "GET"
    assert request.url.host == "api.atlassian.com"
    credentials = b64decode(request.headers["Authorization"].removeprefix("Basic "))
    assert credentials == b"dev@example.com:jira-test-token"
    jql = request.url.params["jql"]
    assert "assignee = currentUser()" in jql
    assert "statusCategory != Done" in jql
    assert "ORDER BY priority DESC" in jql


def test_keeps_jiras_priority_order_and_puts_undated_last(
    signed_in: TestClient, jira: FakeJira
) -> None:
    # Company-specific names: only Jira knows that Blocker outranks Someday.
    blocker, someday = {"name": "Blocker"}, {"name": "Someday"}
    jira.has(
        issue("ABC-1", priority=blocker),
        issue("ABC-2", priority=blocker, duedate="2027-02-01"),
        issue("ABC-3", priority=blocker, duedate="2027-01-01"),
        issue("ABC-4", priority=someday, duedate="2026-12-01"),
    )
    tasks = signed_in.get("/api/jira/tasks").json()["tasks"]
    assert [t["key"] for t in tasks] == ["ABC-3", "ABC-2", "ABC-1", "ABC-4"]


def test_says_when_there_are_more(signed_in: TestClient, jira: FakeJira) -> None:
    jira.has(issue("ABC-1"), nextPageToken="next")
    assert signed_in.get("/api/jira/tasks").json()["has_more"] is True


def test_no_open_tasks(signed_in: TestClient, jira: FakeJira) -> None:
    response = signed_in.get("/api/jira/tasks")
    assert response.json() == {"tasks": [], "has_more": False}


def test_empty_list_from_a_rejected_token_is_an_error(
    signed_in: TestClient, jira: FakeJira
) -> None:
    jira.myself = httpx.Response(401)
    response = signed_in.get("/api/jira/tasks")
    assert response.status_code == 502
    assert response.json()["error"]["code"] == "jira_auth_failed"


@pytest.mark.parametrize(
    ("answer", "status", "code"),
    [
        (httpx.Response(401), 502, "jira_auth_failed"),
        (httpx.Response(403), 502, "jira_auth_failed"),
        (httpx.Response(404), 502, "jira_auth_failed"),
        (httpx.Response(302), 503, "jira_unavailable"),
        (httpx.Response(429), 503, "jira_unavailable"),
        (httpx.Response(500), 503, "jira_unavailable"),
        (httpx.ConnectTimeout("slow"), 503, "jira_unavailable"),
        (httpx.Response(200, text="<html>"), 503, "jira_unavailable"),
        (httpx.Response(200, json={"issues": [{}]}), 503, "jira_unavailable"),
    ],
)
def test_jira_failures(
    signed_in: TestClient,
    jira: FakeJira,
    capsys: pytest.CaptureFixture[str],
    answer: httpx.Response | Exception,
    status: int,
    code: str,
) -> None:
    jira.search = answer
    response = signed_in.get("/api/jira/tasks")
    assert response.status_code == status
    assert response.json()["error"]["code"] == code
    assert "jira-test-token" not in response.text + capsys.readouterr().out


def test_not_configured(signed_in: TestClient) -> None:
    response = signed_in.get("/api/jira/tasks")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "jira_not_configured"


def test_tests_ignore_real_jira_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    for name, value in {
        "JIRA_SITE_URL": CONFIG.site_url,
        "JIRA_CLOUD_ID": str(CONFIG.cloud_id),
        "JIRA_EMAIL": CONFIG.email,
        "JIRA_API_TOKEN": "real",
    }.items():
        monkeypatch.setenv(name, value)
    assert make_settings("postgresql+psycopg://u@localhost/x_test").jira is None
