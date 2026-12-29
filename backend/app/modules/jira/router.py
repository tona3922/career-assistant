from collections.abc import Iterator
from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.core.errors import AppError
from app.modules.identity.dependencies import CurrentUser
from app.modules.jira import service
from app.modules.jira.client import JiraClient
from app.modules.jira.schemas import JiraTaskList

router = APIRouter(prefix="/jira", tags=["jira"])


class JiraNotConfiguredError(AppError):
    status_code = 503
    code = "jira_not_configured"


def get_jira_client(request: Request) -> Iterator[JiraClient]:
    config = request.app.state.settings.jira
    if config is None:
        raise JiraNotConfiguredError("Jira isn't set up yet.")
    client = JiraClient(config)
    try:
        yield client
    finally:
        client.close()


@router.get("/tasks")
def list_tasks(
    user: CurrentUser,  # first, so signed-out visitors never reach Jira
    client: Annotated[JiraClient, Depends(get_jira_client)],
) -> JiraTaskList:
    return service.list_open_tasks(client)
