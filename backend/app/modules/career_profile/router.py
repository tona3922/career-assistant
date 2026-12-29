from collections.abc import Sequence
from uuid import UUID

from fastapi import APIRouter, status

from app.core.db import SessionDep
from app.modules.career_profile import service
from app.modules.career_profile.models import CareerProfile, WorkExperience
from app.modules.career_profile.schemas import (
    ExperienceRead,
    ExperienceWrite,
    ProfileRead,
    ProfileWrite,
)
from app.modules.identity.dependencies import CurrentUser

router = APIRouter(prefix="/profile", tags=["career profile"])


@router.get("", response_model=ProfileRead)
def get_profile(user: CurrentUser, session: SessionDep) -> CareerProfile:
    return service.get_profile(session, user.id)


@router.put("", response_model=ProfileRead)
def save_profile(
    body: ProfileWrite, user: CurrentUser, session: SessionDep
) -> CareerProfile:
    return service.save_profile(session, user.id, body)


@router.get("/experiences", response_model=list[ExperienceRead])
def list_experiences(
    user: CurrentUser, session: SessionDep
) -> Sequence[WorkExperience]:
    return service.list_experiences(session, user.id)


@router.post(
    "/experiences", response_model=ExperienceRead, status_code=status.HTTP_201_CREATED
)
def add_experience(
    body: ExperienceWrite, user: CurrentUser, session: SessionDep
) -> WorkExperience:
    return service.add_experience(session, user.id, body)


@router.put("/experiences/{experience_id}", response_model=ExperienceRead)
def update_experience(
    experience_id: UUID, body: ExperienceWrite, user: CurrentUser, session: SessionDep
) -> WorkExperience:
    return service.update_experience(session, user.id, experience_id, body)


@router.delete("/experiences/{experience_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_experience(
    experience_id: UUID, user: CurrentUser, session: SessionDep
) -> None:
    service.delete_experience(session, user.id, experience_id)
