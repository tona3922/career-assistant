from uuid import UUID

from fastapi import APIRouter, status

from app.core.db import SessionDep
from app.modules.identity.dependencies import CurrentUser
from app.modules.skills import service
from app.modules.skills.models import Skill, SkillAssessment
from app.modules.skills.schemas import (
    AssessmentRead,
    AssessmentWrite,
    SkillCreate,
    SkillRead,
    SkillWithHistory,
    SkillWithLevel,
    SkillWrite,
)

router = APIRouter(prefix="/skills", tags=["skills"])


def _with_level(skill: Skill, current: SkillAssessment | None) -> SkillWithLevel:
    return SkillWithLevel(
        **SkillRead.model_validate(skill).model_dump(),
        current=AssessmentRead.model_validate(current) if current else None,
    )


@router.get("")
def list_skills(
    user: CurrentUser, session: SessionDep, archived: bool = False
) -> list[SkillWithLevel]:
    rows = service.list_skills(session, user.id, archived=archived)
    return [_with_level(skill, current) for skill, current in rows]


@router.post("", status_code=status.HTTP_201_CREATED)
def create_skill(
    body: SkillCreate, user: CurrentUser, session: SessionDep
) -> SkillWithLevel:
    return _with_level(*service.create_skill(session, user.id, body))


@router.get("/{skill_id}")
def get_skill(
    skill_id: UUID, user: CurrentUser, session: SessionDep
) -> SkillWithHistory:
    skill = service.get_skill(session, user.id, skill_id)
    assessments = service.list_assessments(session, user.id, skill_id)
    return SkillWithHistory(
        **SkillRead.model_validate(skill).model_dump(),
        assessments=[AssessmentRead.model_validate(a) for a in assessments],
    )


@router.put("/{skill_id}", response_model=SkillRead)
def update_skill(
    skill_id: UUID, body: SkillWrite, user: CurrentUser, session: SessionDep
) -> Skill:
    return service.update_skill(session, user.id, skill_id, body)


@router.delete("/{skill_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_skill(skill_id: UUID, user: CurrentUser, session: SessionDep) -> None:
    service.delete_skill(session, user.id, skill_id)


@router.post(
    "/{skill_id}/assessments",
    response_model=AssessmentRead,
    status_code=status.HTTP_201_CREATED,
)
def assess_skill(
    skill_id: UUID, body: AssessmentWrite, user: CurrentUser, session: SessionDep
) -> SkillAssessment:
    return service.assess_skill(session, user.id, skill_id, body)


@router.post("/{skill_id}/archive", response_model=SkillRead)
def archive_skill(skill_id: UUID, user: CurrentUser, session: SessionDep) -> Skill:
    return service.set_archived(session, user.id, skill_id, archived=True)


@router.post("/{skill_id}/restore", response_model=SkillRead)
def restore_skill(skill_id: UUID, user: CurrentUser, session: SessionDep) -> Skill:
    return service.set_archived(session, user.id, skill_id, archived=False)
