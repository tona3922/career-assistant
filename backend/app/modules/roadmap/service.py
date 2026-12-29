from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.core.errors import NotFoundError
from app.modules.roadmap.models import Activity, Goal, GoalSkill, Milestone
from app.modules.roadmap.schemas import (
    ActivityStatus,
    ActivityWrite,
    GoalStatus,
    GoalWrite,
    MilestoneWrite,
)
from app.modules.skills import service as skills_service


@dataclass(frozen=True)
class Progress:
    """Calculated from activities, never stored. Skipped ones don't count."""

    done: int
    total: int

    @classmethod
    def of(cls, activities: Iterable[Activity]) -> "Progress":
        statuses = [a.status for a in activities if a.status != "skipped"]
        return cls(done=statuses.count("done"), total=len(statuses))


@dataclass(frozen=True)
class SkillTarget:
    skill_id: UUID
    name: str
    target_level: int
    current_level: int | None

    @property
    def gap(self) -> int | None:
        if self.current_level is None:
            return None
        return max(self.target_level - self.current_level, 0)


# Goals


def list_goals(
    session: Session, user_id: UUID, *, status: GoalStatus | None = None
) -> list[tuple[Goal, Progress]]:
    """Goals with their progress. Nearest target date first, undated last."""
    query = (
        select(
            Goal,
            func.count(Activity.id).filter(Activity.status == "done"),
            func.count(Activity.id).filter(Activity.status != "skipped"),
        )
        .outerjoin(Milestone, Milestone.goal_id == Goal.id)
        .outerjoin(Activity, Activity.milestone_id == Milestone.id)
        .where(Goal.user_id == user_id)
        .group_by(Goal.id)
        .order_by(Goal.target_date.asc().nulls_last(), Goal.id)
    )
    if status:
        query = query.where(Goal.status == status)
    return [
        (goal, Progress(done, total)) for goal, done, total in session.execute(query)
    ]


def get_goal(session: Session, user_id: UUID, goal_id: UUID) -> Goal:
    # Someone else's goal looks the same as a missing one.
    goal = session.scalar(
        select(Goal).where(Goal.id == goal_id, Goal.user_id == user_id)
    )
    if goal is None:
        raise NotFoundError("This goal doesn't exist.")
    return goal


def create_goal(session: Session, user_id: UUID, data: GoalWrite) -> Goal:
    goal = Goal(user_id=user_id, **data.model_dump())
    session.add(goal)
    session.commit()
    return goal


def update_goal(
    session: Session, user_id: UUID, goal_id: UUID, data: GoalWrite
) -> Goal:
    goal = get_goal(session, user_id, goal_id)
    for field, value in data.model_dump().items():
        setattr(goal, field, value)
    session.commit()
    return goal


def delete_goal(session: Session, user_id: UUID, goal_id: UUID) -> None:
    """Delete a goal with its targets, milestones, and activities."""
    session.delete(get_goal(session, user_id, goal_id))
    session.commit()


# Skill targets


def list_skill_targets(
    session: Session, user_id: UUID, goal_id: UUID
) -> list[SkillTarget]:
    """The skills a goal needs, by name, next to their current levels."""
    goal = get_goal(session, user_id, goal_id)
    rows = session.execute(
        select(GoalSkill.skill_id, GoalSkill.target_level).where(
            GoalSkill.goal_id == goal.id
        )
    )
    target_levels = {skill_id: level for skill_id, level in rows}
    skills = skills_service.find_skills(session, user_id, target_levels.keys())
    return [
        SkillTarget(
            skill_id=skill.id,
            name=skill.name,
            target_level=target_levels[skill.id],
            current_level=current.level if current else None,
        )
        for skill, current in skills
    ]


def set_skill_target(
    session: Session, user_id: UUID, goal_id: UUID, skill_id: UUID, target_level: int
) -> SkillTarget:
    goal = get_goal(session, user_id, goal_id)
    skill = skills_service.get_skill(session, user_id, skill_id)
    # One statement, so sending the same request twice at once can't fail.
    session.execute(
        insert(GoalSkill)
        .values(goal_id=goal.id, skill_id=skill.id, target_level=target_level)
        .on_conflict_do_update(
            index_elements=[GoalSkill.goal_id, GoalSkill.skill_id],
            set_={"target_level": target_level},
        )
    )
    session.commit()
    [(_, current)] = skills_service.find_skills(session, user_id, [skill.id])
    return SkillTarget(
        skill_id=skill.id,
        name=skill.name,
        target_level=target_level,
        current_level=current.level if current else None,
    )


def remove_skill_target(
    session: Session, user_id: UUID, goal_id: UUID, skill_id: UUID
) -> None:
    goal = get_goal(session, user_id, goal_id)
    removed = session.scalar(
        delete(GoalSkill)
        .where(GoalSkill.goal_id == goal.id, GoalSkill.skill_id == skill_id)
        .returning(GoalSkill.skill_id)
    )
    if removed is None:
        raise NotFoundError("This goal doesn't target that skill.")
    session.commit()


# Milestones


def list_milestones(
    session: Session, user_id: UUID, goal_id: UUID
) -> list[tuple[Milestone, list[Activity]]]:
    """A goal's milestones by due date, each with its activities by week."""
    goal = get_goal(session, user_id, goal_id)
    milestones = session.scalars(
        select(Milestone)
        .where(Milestone.goal_id == goal.id)
        .order_by(Milestone.due_on, Milestone.id)
    ).all()
    activities: Sequence[Activity] = session.scalars(
        select(Activity)
        .where(Activity.milestone_id.in_([m.id for m in milestones]))
        .order_by(Activity.week_of.asc().nulls_last(), Activity.id)
    ).all()
    return [
        (milestone, [a for a in activities if a.milestone_id == milestone.id])
        for milestone in milestones
    ]


def add_milestone(
    session: Session, user_id: UUID, goal_id: UUID, data: MilestoneWrite
) -> Milestone:
    goal = get_goal(session, user_id, goal_id)
    milestone = Milestone(goal_id=goal.id, **data.model_dump())
    session.add(milestone)
    session.commit()
    return milestone


def update_milestone(
    session: Session, user_id: UUID, milestone_id: UUID, data: MilestoneWrite
) -> Milestone:
    milestone = _get_milestone(session, user_id, milestone_id)
    for field, value in data.model_dump().items():
        setattr(milestone, field, value)
    session.commit()
    return milestone


def delete_milestone(session: Session, user_id: UUID, milestone_id: UUID) -> None:
    """Delete a milestone and its activities."""
    session.delete(_get_milestone(session, user_id, milestone_id))
    session.commit()


# Activities


def add_activity(
    session: Session, user_id: UUID, milestone_id: UUID, data: ActivityWrite
) -> Activity:
    milestone = _get_milestone(session, user_id, milestone_id)
    _check_skill(session, user_id, data)
    activity = Activity(milestone_id=milestone.id, **data.model_dump())
    session.add(activity)
    session.commit()
    return activity


def update_activity(
    session: Session, user_id: UUID, activity_id: UUID, data: ActivityWrite
) -> Activity:
    activity = _get_activity(session, user_id, activity_id)
    _check_skill(session, user_id, data)
    for field, value in data.model_dump().items():
        setattr(activity, field, value)
    session.commit()
    return activity


def set_activity_status(
    session: Session, user_id: UUID, activity_id: UUID, status: ActivityStatus
) -> Activity:
    activity = _get_activity(session, user_id, activity_id)
    # Repeating the same status keeps the original completion time.
    if activity.status != status:
        activity.status = status
        activity.completed_at = datetime.now(UTC) if status == "done" else None
        session.commit()
    return activity


def delete_activity(session: Session, user_id: UUID, activity_id: UUID) -> None:
    session.delete(_get_activity(session, user_id, activity_id))
    session.commit()


def _get_milestone(session: Session, user_id: UUID, milestone_id: UUID) -> Milestone:
    milestone = session.scalar(
        select(Milestone)
        .join(Goal, Goal.id == Milestone.goal_id)
        .where(Milestone.id == milestone_id, Goal.user_id == user_id)
    )
    if milestone is None:
        raise NotFoundError("This milestone doesn't exist.")
    return milestone


def _get_activity(session: Session, user_id: UUID, activity_id: UUID) -> Activity:
    activity = session.scalar(
        select(Activity)
        .join(Milestone, Milestone.id == Activity.milestone_id)
        .join(Goal, Goal.id == Milestone.goal_id)
        .where(Activity.id == activity_id, Goal.user_id == user_id)
    )
    if activity is None:
        raise NotFoundError("This activity doesn't exist.")
    return activity


def _check_skill(session: Session, user_id: UUID, data: ActivityWrite) -> None:
    """The database only checks that the skill exists, not whose it is."""
    if data.skill_id:
        skills_service.get_skill(session, user_id, data.skill_id)
