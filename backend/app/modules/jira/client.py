"""The only code that talks to Jira. It sends GET requests and nothing else."""

from collections.abc import Mapping
from datetime import date
from typing import Any

import httpx
import structlog
from pydantic import BaseModel, ValidationError

from app.core.config import JiraConfig
from app.core.errors import AppError

logger = structlog.get_logger(__name__)

PAGE_SIZE = 100
# Jira ranks priorities in the order the company set up, so let it do the sorting.
OPEN_TASKS = (
    "assignee = currentUser() AND statusCategory != Done "
    "ORDER BY priority DESC, duedate ASC, updated DESC"
)


class JiraAuthError(AppError):
    # Not 401: that would mean the user is signed out of this app.
    status_code = 502
    code = "jira_auth_failed"

    def __init__(self) -> None:
        super().__init__(
            "Jira didn't accept the login. Check the cloud ID, email, and API "
            "token in backend/.env, and that the token hasn't expired."
        )


class JiraUnavailableError(AppError):
    status_code = 503
    code = "jira_unavailable"

    def __init__(self) -> None:
        super().__init__("Jira isn't responding properly. Try again in a minute.")


class Named(BaseModel):
    name: str


class StatusCategory(BaseModel):
    key: str


class Status(Named):
    statusCategory: StatusCategory  # Jira's own field name


class IssueFields(BaseModel):
    summary: str
    status: Status
    project: Named
    issuetype: Named
    priority: Named | None = None
    duedate: date | None = None


class Issue(BaseModel):
    key: str
    fields: IssueFields


class SearchResult(BaseModel):
    issues: list[Issue]
    nextPageToken: str | None = None  # absent on the last page


class JiraClient:
    def __init__(
        self, config: JiraConfig, transport: httpx.BaseTransport | None = None
    ) -> None:
        self.site_url = config.site_url
        self._http = httpx.Client(
            # Tokens limited to certain scopes only work through this address.
            base_url=f"https://api.atlassian.com/ex/jira/{config.cloud_id}/rest/api/3",
            auth=(config.email, config.api_token.get_secret_value()),
            headers={"Accept": "application/json"},
            timeout=10,
            transport=transport,  # tests pass a fake Jira here
        )

    def close(self) -> None:
        self._http.close()

    def search_open_tasks(self) -> SearchResult:
        """The first page of the user's unfinished issues, in Jira's order."""
        body = self._get(
            "/search/jql",
            {
                "jql": OPEN_TASKS,
                "fields": ",".join(IssueFields.model_fields),
                "maxResults": PAGE_SIZE,
            },
        )
        try:
            result = SearchResult.model_validate(body)
        except ValidationError as exc:
            # Log where the problem is, not the values: they are company data.
            fields = [e["loc"] for e in exc.errors(include_input=False)]
            logger.error("jira_unexpected_response", fields=fields)
            raise JiraUnavailableError from None
        if not result.issues:
            # Jira may treat a rejected token as an anonymous visitor who can see
            # no issues. This request fails in that case.
            self._get("/myself")
        return result

    def _get(self, path: str, params: Mapping[str, str | int] | None = None) -> Any:
        try:
            response = self._http.get(path, params=params)
        except httpx.HTTPError as exc:
            logger.warning("jira_request_failed", error=type(exc).__name__)
            raise JiraUnavailableError from exc
        if response.status_code in (401, 403, 404):  # 404: wrong cloud ID
            logger.warning("jira_login_rejected", status=response.status_code)
            raise JiraAuthError
        if response.status_code != 200:
            logger.warning("jira_request_failed", status=response.status_code)
            raise JiraUnavailableError
        try:
            return response.json()
        except ValueError:
            logger.error("jira_unexpected_response", fields=[])
            raise JiraUnavailableError from None
