from datetime import date
from typing import Literal

from pydantic import BaseModel


class JiraTask(BaseModel):
    key: str
    title: str
    url: str
    project: str
    type: str
    priority: str | None
    status: str
    status_category: Literal["todo", "in_progress"]
    due_on: date | None


class JiraTaskList(BaseModel):
    tasks: list[JiraTask]
    has_more: bool  # Jira has more open tasks than are listed here
