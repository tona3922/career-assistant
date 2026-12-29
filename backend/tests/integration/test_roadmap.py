from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.modules.identity import service as identity_service
from app.modules.roadmap import service
from app.modules.roadmap.models import Activity, Goal, GoalSkill, Milestone
from app.modules.roadmap.schemas import ActivityWrite, GoalWrite, MilestoneWrite
from app.modules.skills import service as skills_service
from app.modules.skills.schemas import SkillCreate

pytestmark = pytest.mark.integration

GOAL: dict[str, Any] = {"title": "Become a full-stack engineer"}
MILESTONE: dict[str, Any] = {"title": "Deploy one API", "due_on": "2027-01-31"}
ACTIVITY: dict[str, Any] = {
    "title": "Write the schema",
    "week_of": "2027-01-04",
    "estimated_minutes": 90,
}


def post(client: TestClient, path: str, body: dict[str, Any]) -> dict[str, Any]:
    response = client.post(path, json=body)
    assert response.status_code == 201, response.text
    created: dict[str, Any] = response.json()
    return created


def add_goal(client: TestClient, **changes: Any) -> str:
    return str(post(client, "/api/goals", GOAL | changes)["id"])


def add_milestone(client: TestClient, goal_id: str, **changes: Any) -> str:
    path = f"/api/goals/{goal_id}/milestones"
    return str(post(client, path, MILESTONE | changes)["id"])


def add_activity(client: TestClient, milestone_id: str, **changes: Any) -> str:
    path = f"/api/milestones/{milestone_id}/activities"
    return str(post(client, path, ACTIVITY | changes)["id"])


def add_skill(client: TestClient, name: str, level: int | None = None) -> str:
    body: dict[str, Any] = {"name": name, "kind": "technical"}
    if level is not None:
        body["assessment"] = {"level": level, "confidence": 3}
    return str(post(client, "/api/skills", body)["id"])


def set_status(client: TestClient, activity_id: str, status: str) -> dict[str, Any]:
    response = client.put(
        f"/api/activities/{activity_id}/status", json={"status": status}
    )
    assert response.status_code == 200, response.text
    body: dict[str, Any] = response.json()
    return body


def set_target(client: TestClient, goal_id: str, skill_id: str, level: int) -> Any:
    response = client.put(
        f"/api/goals/{goal_id}/skills/{skill_id}", json={"target_level": level}
    )
    assert response.status_code == 200, response.text
    return response.json()


def get_goal(client: TestClient, goal_id: str) -> dict[str, Any]:
    response = client.get(f"/api/goals/{goal_id}")
    assert response.status_code == 200, response.text
    body: dict[str, Any] = response.json()
    return body


ITEM_ENDPOINTS = [
    ("GET", "/api/goals/{goal}", None),
    ("PUT", "/api/goals/{goal}", GOAL),
    ("DELETE", "/api/goals/{goal}", None),
    ("PUT", "/api/goals/{goal}/skills/{skill}", {"target_level": 3}),
    ("DELETE", "/api/goals/{goal}/skills/{skill}", None),
    ("POST", "/api/goals/{goal}/milestones", MILESTONE),
    ("PUT", "/api/milestones/{milestone}", MILESTONE),
    ("DELETE", "/api/milestones/{milestone}", None),
    ("POST", "/api/milestones/{milestone}/activities", ACTIVITY),
    ("PUT", "/api/activities/{activity}", ACTIVITY),
    ("PUT", "/api/activities/{activity}/status", {"status": "done"}),
    ("DELETE", "/api/activities/{activity}", None),
]


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [("GET", "/api/goals", None), ("POST", "/api/goals", GOAL), *ITEM_ENDPOINTS],
)
def test_requires_login(
    client: TestClient, method: str, path: str, body: dict[str, Any] | None
) -> None:
    some_id = uuid4()
    path = path.format(goal=some_id, skill=some_id, milestone=some_id, activity=some_id)
    assert client.request(method, path, json=body).status_code == 401


@pytest.fixture
def theirs(session: Session) -> dict[str, UUID]:
    """Another user's goal, with one of everything in it."""
    other = identity_service.create_user(
        session, "other@example.com", "another long password"
    )
    skill, _ = skills_service.create_skill(
        session, other.id, SkillCreate(name="Theirs", kind="technical")
    )
    goal = service.create_goal(session, other.id, GoalWrite.model_validate(GOAL))
    service.set_skill_target(session, other.id, goal.id, skill.id, 2)
    milestone = service.add_milestone(
        session, other.id, goal.id, MilestoneWrite.model_validate(MILESTONE)
    )
    activity = service.add_activity(
        session, other.id, milestone.id, ActivityWrite.model_validate(ACTIVITY)
    )
    return {
        "user": other.id,
        "goal": goal.id,
        "skill": skill.id,
        "milestone": milestone.id,
        "activity": activity.id,
    }


@pytest.mark.parametrize(("method", "path", "body"), ITEM_ENDPOINTS)
def test_cannot_touch_another_users_roadmap(
    signed_in: TestClient,
    session: Session,
    theirs: dict[str, UUID],
    method: str,
    path: str,
    body: dict[str, Any] | None,
) -> None:
    response = signed_in.request(method, path.format(**theirs), json=body)
    assert response.status_code == 404
    assert signed_in.get("/api/goals").json() == []

    [target] = service.list_skill_targets(session, theirs["user"], theirs["goal"])
    assert target.target_level == 2
    [(_, [activity])] = service.list_milestones(session, theirs["user"], theirs["goal"])
    assert activity.status == "todo"


def test_cannot_use_another_users_skill(
    signed_in: TestClient, theirs: dict[str, UUID]
) -> None:
    goal_id = add_goal(signed_in)
    milestone_id = add_milestone(signed_in, goal_id)
    activity_id = add_activity(signed_in, milestone_id)
    body = ACTIVITY | {"skill_id": str(theirs["skill"])}

    responses = [
        signed_in.put(
            f"/api/goals/{goal_id}/skills/{theirs['skill']}", json={"target_level": 3}
        ),
        signed_in.post(f"/api/milestones/{milestone_id}/activities", json=body),
        signed_in.put(f"/api/activities/{activity_id}", json=body),
    ]
    assert [r.status_code for r in responses] == [404, 404, 404]


def test_goals_are_sorted_and_filtered(signed_in: TestClient) -> None:
    add_goal(signed_in, title="Someday")
    add_goal(signed_in, title="Later", target_date="2027-12-31")
    add_goal(signed_in, title="Soon", target_date="2027-03-31", status="paused")

    def titles(**params: str) -> list[str]:
        response = signed_in.get("/api/goals", params=params)
        return [goal["title"] for goal in response.json()]

    assert titles() == ["Soon", "Later", "Someday"]
    assert titles(status="active") == ["Later", "Someday"]
    assert signed_in.get("/api/goals?status=lost").status_code == 422


def test_edit_goal(signed_in: TestClient) -> None:
    goal_id = add_goal(signed_in, description="Why", target_date="2027-06-30")
    response = signed_in.put(
        f"/api/goals/{goal_id}",
        json={"title": "Lead a team", "description": " ", "status": "completed"},
    )
    assert response.status_code == 200
    assert response.json() == {
        "id": goal_id,
        "title": "Lead a team",
        "description": None,
        "target_date": None,
        "status": "completed",
    }


def test_progress_counts_activities_except_skipped(signed_in: TestClient) -> None:
    goal_id = add_goal(signed_in)
    empty_id = add_goal(signed_in, title="Empty")
    first = add_milestone(signed_in, goal_id)
    second = add_milestone(signed_in, goal_id, due_on="2027-02-28")
    set_status(signed_in, add_activity(signed_in, first), "done")
    set_status(signed_in, add_activity(signed_in, first), "skipped")
    add_activity(signed_in, second)

    goal = get_goal(signed_in, goal_id)
    assert goal["progress"] == {"done": 1, "total": 2}
    assert [m["progress"] for m in goal["milestones"]] == [
        {"done": 1, "total": 1},
        {"done": 0, "total": 1},
    ]
    listed = {g["id"]: g["progress"] for g in signed_in.get("/api/goals").json()}
    assert listed == {
        goal_id: {"done": 1, "total": 2},
        empty_id: {"done": 0, "total": 0},
    }
    # Finishing the work doesn't complete the goal: that is the user's decision.
    assert goal["status"] == "active"


def test_milestones_and_activities_are_in_date_order(signed_in: TestClient) -> None:
    goal_id = add_goal(signed_in)
    add_milestone(signed_in, goal_id, title="Second", due_on="2027-02-28")
    first = add_milestone(signed_in, goal_id, title="First")
    add_activity(signed_in, first, title="Unplanned", week_of=None)
    add_activity(signed_in, first, title="Week 2", week_of="2027-01-11")
    add_activity(signed_in, first, title="Week 1", week_of="2027-01-04")

    milestones = get_goal(signed_in, goal_id)["milestones"]
    assert [m["title"] for m in milestones] == ["First", "Second"]
    assert [a["title"] for a in milestones[0]["activities"]] == [
        "Week 1",
        "Week 2",
        "Unplanned",
    ]


def test_skill_gaps(signed_in: TestClient) -> None:
    goal_id = add_goal(signed_in)
    postgres = add_skill(signed_in, "PostgreSQL", level=2)
    react = add_skill(signed_in, "React", level=5)
    redis = add_skill(signed_in, "Redis")
    for skill_id in (postgres, react, redis):
        set_target(signed_in, goal_id, skill_id, 3)
    # Setting it again changes the target instead of adding a second one.
    changed = set_target(signed_in, goal_id, postgres, 4)
    assert (changed["target_level"], changed["gap"]) == (4, 2)
    # An archived skill is still needed by the goal.
    signed_in.post(f"/api/skills/{react}/archive")

    skills = get_goal(signed_in, goal_id)["skills"]
    assert [
        (s["name"], s["target_level"], s["current_level"], s["gap"]) for s in skills
    ] == [("PostgreSQL", 4, 2, 2), ("React", 3, 5, 0), ("Redis", 3, None, None)]

    path = f"/api/goals/{goal_id}/skills/{redis}"
    assert signed_in.delete(path).status_code == 204
    assert signed_in.delete(path).status_code == 404
    assert len(get_goal(signed_in, goal_id)["skills"]) == 2


@pytest.mark.parametrize("level", [0, 6])
def test_rejects_out_of_range_targets(signed_in: TestClient, level: int) -> None:
    goal_id = add_goal(signed_in)
    skill_id = add_skill(signed_in, "Redis")
    response = signed_in.put(
        f"/api/goals/{goal_id}/skills/{skill_id}", json={"target_level": level}
    )
    assert response.status_code == 422


def test_deleting_a_skill_a_goal_needs_is_refused(signed_in: TestClient) -> None:
    goal_id = add_goal(signed_in)
    skill_id = add_skill(signed_in, "Redis", level=1)
    set_target(signed_in, goal_id, skill_id, 3)

    response = signed_in.delete(f"/api/skills/{skill_id}")
    assert response.status_code == 409
    assert "A goal needs this skill" in response.json()["error"]["message"]
    assert get_goal(signed_in, goal_id)["skills"][0]["current_level"] == 1

    signed_in.delete(f"/api/goals/{goal_id}/skills/{skill_id}")
    assert signed_in.delete(f"/api/skills/{skill_id}").status_code == 204


def test_deleting_a_skill_only_unlinks_activities(
    signed_in: TestClient, session: Session
) -> None:
    goal_id = add_goal(signed_in)
    skill_id = add_skill(signed_in, "Redis")
    add_activity(signed_in, add_milestone(signed_in, goal_id), skill_id=skill_id)
    assert signed_in.delete(f"/api/skills/{skill_id}").status_code == 204

    session.expire_all()  # the database cleared the link, not SQLAlchemy
    [milestone] = get_goal(signed_in, goal_id)["milestones"]
    assert milestone["activities"][0]["skill_id"] is None


def test_completion_time_follows_the_status(signed_in: TestClient) -> None:
    activity_id = add_activity(signed_in, add_milestone(signed_in, add_goal(signed_in)))
    done = set_status(signed_in, activity_id, "done")
    assert done["completed_at"]
    assert set_status(signed_in, activity_id, "done") == done

    # Editing the details keeps the status.
    path = f"/api/activities/{activity_id}"
    edited = signed_in.put(path, json={"title": "Renamed"}).json()
    assert (edited["status"], edited["completed_at"]) == ("done", done["completed_at"])
    assert (edited["title"], edited["week_of"]) == ("Renamed", None)

    assert set_status(signed_in, activity_id, "todo")["completed_at"] is None


@pytest.mark.parametrize(
    ("change", "field"),
    [
        ({"title": " "}, "title"),
        ({"week_of": "2027-01-05"}, "week_of"),
        ({"estimated_minutes": 0}, "estimated_minutes"),
        ({"estimated_minutes": 10081}, "estimated_minutes"),
    ],
)
def test_rejects_invalid_activities(
    signed_in: TestClient, change: dict[str, Any], field: str
) -> None:
    milestone_id = add_milestone(signed_in, add_goal(signed_in))
    response = signed_in.post(
        f"/api/milestones/{milestone_id}/activities", json=ACTIVITY | change
    )
    assert response.status_code == 422
    assert response.json()["error"]["details"][0]["field"] == ["body", field]


def test_edit_and_delete_milestone(signed_in: TestClient, session: Session) -> None:
    goal_id = add_goal(signed_in)
    milestone_id = add_milestone(signed_in, goal_id)
    add_activity(signed_in, milestone_id)
    path = f"/api/milestones/{milestone_id}"

    new = {"title": "Deploy two APIs", "due_on": "2027-02-28"}
    assert signed_in.put(path, json=new).json() == new | {"id": milestone_id}
    assert signed_in.delete(path).status_code == 204
    assert get_goal(signed_in, goal_id)["milestones"] == []
    assert session.scalar(select(func.count()).select_from(Activity)) == 0


def test_delete_activity(signed_in: TestClient) -> None:
    goal_id = add_goal(signed_in)
    activity_id = add_activity(signed_in, add_milestone(signed_in, goal_id))
    assert signed_in.delete(f"/api/activities/{activity_id}").status_code == 204
    assert get_goal(signed_in, goal_id)["milestones"][0]["activities"] == []


def count_rows(session: Session) -> list[int | None]:
    return [
        session.scalar(select(func.count()).select_from(model))
        for model in (Goal, GoalSkill, Milestone, Activity)
    ]


def test_deleting_a_goal_removes_everything_inside(
    signed_in: TestClient, session: Session
) -> None:
    goal_id = add_goal(signed_in)
    skill_id = add_skill(signed_in, "Redis")
    set_target(signed_in, goal_id, skill_id, 3)
    add_activity(signed_in, add_milestone(signed_in, goal_id), skill_id=skill_id)
    assert count_rows(session) == [1, 1, 1, 1]

    assert signed_in.delete(f"/api/goals/{goal_id}").status_code == 204
    assert signed_in.get(f"/api/skills/{skill_id}").status_code == 200
    assert count_rows(session) == [0, 0, 0, 0]


def test_deleting_an_account_removes_its_roadmap(test_engine: Engine) -> None:
    # Commits for real, unlike other tests: PostgreSQL checks foreign keys
    # differently for rows created in the same transaction.
    with Session(test_engine, expire_on_commit=False) as session:
        user = identity_service.create_user(
            session, f"{uuid4()}@example.com", "a long enough password"
        )
        skill, _ = skills_service.create_skill(
            session, user.id, SkillCreate(name="Redis", kind="technical")
        )
        goal = service.create_goal(session, user.id, GoalWrite.model_validate(GOAL))
        service.set_skill_target(session, user.id, goal.id, skill.id, 3)
        milestone = service.add_milestone(
            session, user.id, goal.id, MilestoneWrite.model_validate(MILESTONE)
        )
        activity = ActivityWrite.model_validate(ACTIVITY | {"skill_id": skill.id})
        service.add_activity(session, user.id, milestone.id, activity)
        assert count_rows(session) == [1, 1, 1, 1]

        session.delete(user)
        session.commit()
        assert count_rows(session) == [0, 0, 0, 0]
