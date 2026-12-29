from typing import Any
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.identity import service as identity_service
from app.modules.skills import service
from app.modules.skills.models import SkillAssessment
from app.modules.skills.schemas import SkillCreate

pytestmark = pytest.mark.integration

SKILL: dict[str, Any] = {
    "name": "PostgreSQL",
    "kind": "technical",
    "category": "Database",
}


def create(client: TestClient, **changes: Any) -> dict[str, Any]:
    response = client.post("/api/skills", json=SKILL | changes)
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


def names(client: TestClient, *, archived: bool = False) -> list[str]:
    response = client.get("/api/skills", params={"archived": archived})
    return [skill["name"] for skill in response.json()]


ID = uuid4()
SKILL_ENDPOINTS = [
    ("GET", f"/api/skills/{ID}", None),
    ("PUT", f"/api/skills/{ID}", SKILL),
    ("DELETE", f"/api/skills/{ID}", None),
    ("POST", f"/api/skills/{ID}/assessments", {"level": 1, "confidence": 1}),
    ("POST", f"/api/skills/{ID}/archive", None),
    ("POST", f"/api/skills/{ID}/restore", None),
]


@pytest.mark.parametrize(
    ("method", "path", "body"),
    [("GET", "/api/skills", None), ("POST", "/api/skills", SKILL), *SKILL_ENDPOINTS],
)
def test_requires_login(
    client: TestClient, method: str, path: str, body: dict[str, Any] | None
) -> None:
    assert client.request(method, path, json=body).status_code == 401


@pytest.mark.parametrize(("method", "path", "body"), SKILL_ENDPOINTS)
def test_cannot_touch_another_users_skill(
    signed_in: TestClient,
    session: Session,
    method: str,
    path: str,
    body: dict[str, Any] | None,
) -> None:
    other = identity_service.create_user(
        session, "other@example.com", "another long password"
    )
    skill, _ = service.create_skill(
        session, other.id, SkillCreate.model_validate(SKILL)
    )
    path = path.replace(str(ID), str(skill.id))

    assert signed_in.request(method, path, json=body).status_code == 404
    assert names(signed_in) == []
    [(theirs, current)] = service.list_skills(session, other.id)
    assert (theirs.name, theirs.archived_at, current) == ("PostgreSQL", None, None)


def test_current_level_is_the_latest_assessment(signed_in: TestClient) -> None:
    skill = create(signed_in, assessment={"level": 2, "confidence": 3})
    assert skill["current"]["level"] == 2
    create(signed_in, name="Redis")

    path = f"/api/skills/{skill['id']}"
    for level, evidence in [(4, "Tuned a slow query"), (3, "  ")]:
        response = signed_in.post(
            f"{path}/assessments",
            json={"level": level, "confidence": 5, "evidence": evidence},
        )
        assert response.status_code == 201

    postgres, redis = signed_in.get("/api/skills").json()
    assert postgres["current"]["level"] == 3
    assert redis["current"] is None

    history = signed_in.get(path).json()["assessments"]
    assert [a["level"] for a in history] == [3, 4, 2]
    assert [a["evidence"] for a in history] == [None, "Tuned a slow query", None]


@pytest.mark.parametrize(
    "change", [{"level": -1}, {"level": 6}, {"confidence": 0}, {"confidence": 6}]
)
def test_rejects_out_of_range_assessments(
    signed_in: TestClient, change: dict[str, int]
) -> None:
    skill = create(signed_in)
    response = signed_in.post(
        f"/api/skills/{skill['id']}/assessments",
        json={"level": 3, "confidence": 3} | change,
    )
    assert response.status_code == 422


@pytest.mark.parametrize("change", [{"name": " "}, {"kind": "magic"}])
def test_rejects_invalid_skills(signed_in: TestClient, change: dict[str, str]) -> None:
    assert signed_in.post("/api/skills", json=SKILL | change).status_code == 422


def test_names_are_unique_ignoring_case(signed_in: TestClient) -> None:
    create(signed_in)
    redis = create(signed_in, name="Redis")
    duplicate = SKILL | {"name": "postgresql"}

    assert signed_in.post("/api/skills", json=duplicate).status_code == 409
    path = f"/api/skills/{redis['id']}"
    assert signed_in.put(path, json=duplicate).status_code == 409
    assert names(signed_in) == ["PostgreSQL", "Redis"]


def test_edit_skill(signed_in: TestClient) -> None:
    skill = create(signed_in)
    response = signed_in.put(
        f"/api/skills/{skill['id']}",
        json={"name": "postgreSQL", "kind": "technical", "category": ""},
    )
    assert response.status_code == 200
    assert (response.json()["name"], response.json()["category"]) == (
        "postgreSQL",
        None,
    )


def test_archive_and_restore_keep_history(signed_in: TestClient) -> None:
    skill = create(signed_in, assessment={"level": 2, "confidence": 3})
    path = f"/api/skills/{skill['id']}"

    assert signed_in.post(f"{path}/archive").json()["archived_at"]
    assert names(signed_in) == []
    assert names(signed_in, archived=True) == ["PostgreSQL"]

    assert signed_in.post(f"{path}/restore").json()["archived_at"] is None
    assert names(signed_in) == ["PostgreSQL"]
    assert len(signed_in.get(path).json()["assessments"]) == 1


def test_delete_removes_history(signed_in: TestClient, session: Session) -> None:
    skill = create(signed_in, assessment={"level": 2, "confidence": 3})
    assert signed_in.delete(f"/api/skills/{skill['id']}").status_code == 204
    assert names(signed_in) == []
    assert session.scalar(select(func.count()).select_from(SkillAssessment)) == 0
