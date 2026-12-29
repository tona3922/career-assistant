from datetime import date
from itertools import groupby

from app.modules.jira.client import Issue, JiraClient
from app.modules.jira.schemas import JiraTask, JiraTaskList


def list_open_tasks(client: JiraClient) -> JiraTaskList:
    """The user's unfinished tasks. Highest priority first, then earliest due."""
    result = client.search_open_tasks()
    tasks = [_to_task(issue, client.site_url) for issue in result.issues]
    return JiraTaskList(
        # Jira already grouped the tasks by priority. Sort inside each group, so
        # tasks without a due date come last wherever Jira put them.
        tasks=[
            task
            for _, group in groupby(tasks, key=lambda task: task.priority)
            for task in sorted(group, key=lambda task: task.due_on or date.max)
        ],
        has_more=result.nextPageToken is not None,
    )


def _to_task(issue: Issue, site_url: str) -> JiraTask:
    fields = issue.fields
    in_progress = fields.status.statusCategory.key == "indeterminate"
    return JiraTask(
        key=issue.key,
        title=fields.summary,
        url=f"{site_url}/browse/{issue.key}",
        project=fields.project.name,
        type=fields.issuetype.name,
        priority=fields.priority.name if fields.priority else None,
        status=fields.status.name,
        status_category="in_progress" if in_progress else "todo",
        due_on=fields.duedate,
    )
