from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.modules.career_profile.models import CareerProfile, WorkExperience
from app.modules.career_profile.schemas import ExperienceWrite, ProfileWrite


def get_profile(session: Session, user_id: UUID) -> CareerProfile:
    profile = session.get(CareerProfile, user_id)
    if profile is None:
        raise NotFoundError("You haven't created a career profile yet.")
    return profile


def save_profile(session: Session, user_id: UUID, data: ProfileWrite) -> CareerProfile:
    """Create the profile, or replace every field of the existing one."""
    profile = session.get(CareerProfile, user_id)
    if profile is None:
        profile = CareerProfile(user_id=user_id, **data.model_dump())
        session.add(profile)
    else:
        for field, value in data.model_dump().items():
            setattr(profile, field, value)
    session.commit()
    return profile


def list_experiences(session: Session, user_id: UUID) -> Sequence[WorkExperience]:
    """Current jobs first, then the most recent."""
    return session.scalars(
        select(WorkExperience)
        .where(WorkExperience.user_id == user_id)
        .order_by(
            WorkExperience.ended_on.desc().nulls_first(),
            WorkExperience.started_on.desc(),
            WorkExperience.id,
        )
    ).all()


def add_experience(
    session: Session, user_id: UUID, data: ExperienceWrite
) -> WorkExperience:
    experience = WorkExperience(user_id=user_id, **data.model_dump())
    session.add(experience)
    session.commit()
    return experience


def update_experience(
    session: Session, user_id: UUID, experience_id: UUID, data: ExperienceWrite
) -> WorkExperience:
    experience = _get_experience(session, user_id, experience_id)
    for field, value in data.model_dump().items():
        setattr(experience, field, value)
    session.commit()
    return experience


def delete_experience(session: Session, user_id: UUID, experience_id: UUID) -> None:
    session.delete(_get_experience(session, user_id, experience_id))
    session.commit()


def _get_experience(
    session: Session, user_id: UUID, experience_id: UUID
) -> WorkExperience:
    # Someone else's entry looks the same as a missing one.
    experience = session.scalar(
        select(WorkExperience).where(
            WorkExperience.id == experience_id, WorkExperience.user_id == user_id
        )
    )
    if experience is None:
        raise NotFoundError("This work experience doesn't exist.")
    return experience
