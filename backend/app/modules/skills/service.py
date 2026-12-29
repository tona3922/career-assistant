from collections.abc import Collection, Sequence
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import ColumnElement, func, select, text, true
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, aliased

from app.core.errors import ConflictError, NotFoundError
from app.modules.skills.models import Skill, SkillAssessment
from app.modules.skills.schemas import AssessmentWrite, SkillCreate, SkillWrite


def list_skills(
    session: Session, user_id: UUID, *, archived: bool = False
) -> list[tuple[Skill, SkillAssessment | None]]:
    """Active or archived skills, each with its latest assessment, by name."""
    return _with_latest(
        session,
        user_id,
        Skill.archived_at.is_not(None) if archived else Skill.archived_at.is_(None),
    )


def find_skills(
    session: Session, user_id: UUID, skill_ids: Collection[UUID]
) -> list[tuple[Skill, SkillAssessment | None]]:
    """The given skills, archived or not, like list_skills."""
    return _with_latest(session, user_id, Skill.id.in_(skill_ids))


def _with_latest(
    session: Session, user_id: UUID, condition: ColumnElement[bool]
) -> list[tuple[Skill, SkillAssessment | None]]:
    # LATERAL runs the subquery once per skill, so "latest" is LIMIT 1.
    latest = (
        select(SkillAssessment)
        .where(SkillAssessment.skill_id == Skill.id)
        .order_by(SkillAssessment.assessed_at.desc(), SkillAssessment.id.desc())
        .limit(1)
        .lateral()
    )
    current = aliased(SkillAssessment, latest)
    rows = session.execute(
        select(Skill, current)
        .outerjoin(current, true())
        .where(Skill.user_id == user_id, condition)
        .order_by(func.lower(Skill.name))
    )
    return [(skill, assessment) for skill, assessment in rows]


def get_skill(session: Session, user_id: UUID, skill_id: UUID) -> Skill:
    # Someone else's skill looks the same as a missing one.
    skill = session.scalar(
        select(Skill).where(Skill.id == skill_id, Skill.user_id == user_id)
    )
    if skill is None:
        raise NotFoundError("This skill doesn't exist.")
    return skill


def list_assessments(
    session: Session, user_id: UUID, skill_id: UUID
) -> Sequence[SkillAssessment]:
    """A skill's full history, newest first."""
    skill = get_skill(session, user_id, skill_id)
    return session.scalars(
        select(SkillAssessment)
        .where(SkillAssessment.skill_id == skill.id)
        .order_by(SkillAssessment.assessed_at.desc(), SkillAssessment.id.desc())
    ).all()


def create_skill(
    session: Session, user_id: UUID, data: SkillCreate
) -> tuple[Skill, SkillAssessment | None]:
    skill = Skill(user_id=user_id, **data.model_dump(exclude={"assessment"}))
    session.add(skill)
    _flush_unique_name(session)  # also gives the skill its ID

    assessment = None
    if data.assessment:
        assessment = SkillAssessment(skill_id=skill.id, **data.assessment.model_dump())
        session.add(assessment)
    session.commit()
    return skill, assessment


def update_skill(
    session: Session, user_id: UUID, skill_id: UUID, data: SkillWrite
) -> Skill:
    skill = get_skill(session, user_id, skill_id)
    for field, value in data.model_dump().items():
        setattr(skill, field, value)
    _flush_unique_name(session)
    session.commit()
    return skill


def assess_skill(
    session: Session, user_id: UUID, skill_id: UUID, data: AssessmentWrite
) -> SkillAssessment:
    skill = get_skill(session, user_id, skill_id)
    assessment = SkillAssessment(skill_id=skill.id, **data.model_dump())
    session.add(assessment)
    session.commit()
    return assessment


def set_archived(
    session: Session, user_id: UUID, skill_id: UUID, *, archived: bool
) -> Skill:
    skill = get_skill(session, user_id, skill_id)
    if archived != (skill.archived_at is not None):
        skill.archived_at = datetime.now(UTC) if archived else None
        session.commit()
    return skill


def delete_skill(session: Session, user_id: UUID, skill_id: UUID) -> None:
    """Delete a skill and its history. Archive instead to keep them."""
    session.delete(get_skill(session, user_id, skill_id))
    try:
        session.flush()
        # Run the deferred check for goals that need this skill now, not at commit.
        session.execute(text("SET CONSTRAINTS ALL IMMEDIATE"))
    except IntegrityError as exc:
        session.rollback()
        raise ConflictError(
            "A goal needs this skill. Remove it from the goal first, "
            "or archive the skill instead."
        ) from exc
    session.commit()


def _flush_unique_name(session: Session) -> None:
    try:
        session.flush()
    except IntegrityError as exc:
        session.rollback()
        raise ConflictError(
            "You already have a skill with this name. It may be archived."
        ) from exc
