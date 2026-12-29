from typing import Any
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.modules.career_profile import service
from app.modules.career_profile.schemas import ExperienceWrite
from app.modules.identity import service as identity_service

pytestmark = pytest.mark.integration

PROFILE: dict[str, Any] = {
    "career_direction": "Software Engineer",
    "summary": "Frontend developer moving into backend.",
    "learning_style": "Theory and practice",
    "planning_horizon_months": 6,
    "weekly_minutes": 360,
    "timezone": "Asia/Ho_Chi_Minh",
}
JOB: dict[str, Any] = {
    "title": "Frontend Developer",
    "company": "Example Co",
    "started_on": "2024-01-15",
    "ended_on": None,
    "description": None,
}


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", "/api/profile"),
        ("PUT", "/api/profile"),
        ("GET", "/api/profile/experiences"),
        ("POST", "/api/profile/experiences"),
        ("PUT", f"/api/profile/experiences/{uuid4()}"),
        ("DELETE", f"/api/profile/experiences/{uuid4()}"),
    ],
)
def test_requires_login(client: TestClient, method: str, path: str) -> None:
    assert client.request(method, path).status_code == 401


def test_profile_is_missing_until_saved_then_replaced(signed_in: TestClient) -> None:
    assert signed_in.get("/api/profile").status_code == 404

    created = signed_in.put("/api/profile", json=PROFILE)
    assert created.status_code == 200
    assert created.json() == PROFILE

    changed = PROFILE | {"weekly_minutes": 240, "summary": "  "}
    assert signed_in.put("/api/profile", json=changed).status_code == 200
    assert signed_in.get("/api/profile").json() == changed | {"summary": None}


@pytest.mark.parametrize(
    "change",
    [
        {"career_direction": "   "},
        {"planning_horizon_months": 0},
        {"planning_horizon_months": 61},
        {"weekly_minutes": -1},
        {"weekly_minutes": 10081},
        {"timezone": "Mars/Base"},
    ],
)
def test_rejects_invalid_profiles(
    signed_in: TestClient, change: dict[str, Any]
) -> None:
    response = signed_in.put("/api/profile", json=PROFILE | change)
    assert response.status_code == 422
    field = response.json()["error"]["details"][0]["field"]
    assert field == ["body", next(iter(change))]


def test_experience_add_edit_delete(signed_in: TestClient) -> None:
    created = signed_in.post("/api/profile/experiences", json=JOB)
    assert created.status_code == 201
    path = f"/api/profile/experiences/{created.json()['id']}"

    edited = signed_in.put(path, json=JOB | {"title": "Software Engineer"})
    assert edited.json()["title"] == "Software Engineer"
    listed = signed_in.get("/api/profile/experiences").json()
    assert listed == [edited.json()]

    assert signed_in.delete(path).status_code == 204
    assert signed_in.get("/api/profile/experiences").json() == []
    assert signed_in.delete(path).status_code == 404


def test_experiences_list_current_job_first(signed_in: TestClient) -> None:
    for title, started, ended in [
        ("oldest", "2020-01-01", "2021-01-01"),
        ("current", "2023-01-01", None),
        ("middle", "2021-02-01", "2022-12-31"),
    ]:
        signed_in.post(
            "/api/profile/experiences",
            json=JOB | {"title": title, "started_on": started, "ended_on": ended},
        )
    listed = signed_in.get("/api/profile/experiences").json()
    assert [job["title"] for job in listed] == ["current", "middle", "oldest"]


def test_end_date_cannot_precede_start_date(signed_in: TestClient) -> None:
    response = signed_in.post(
        "/api/profile/experiences", json=JOB | {"ended_on": "2024-01-14"}
    )
    assert response.status_code == 422


def test_cannot_touch_another_users_data(
    signed_in: TestClient, session: Session
) -> None:
    other = identity_service.create_user(
        session, "other@example.com", "another long password"
    )
    theirs = service.add_experience(
        session, other.id, ExperienceWrite.model_validate(JOB)
    )
    path = f"/api/profile/experiences/{theirs.id}"

    assert signed_in.get("/api/profile/experiences").json() == []
    assert signed_in.put(path, json=JOB | {"title": "hacked"}).status_code == 404
    assert signed_in.delete(path).status_code == 404
    assert [job.title for job in service.list_experiences(session, other.id)] == [
        JOB["title"]
    ]
