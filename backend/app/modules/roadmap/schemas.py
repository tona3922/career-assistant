from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from app.core.schemas import OptionalLongText, ShortText

GoalStatus = Literal["active", "paused", "completed"]
ActivityStatus = Literal["todo", "done", "skipped"]


def _require_monday(value: date) -> date:
    if value.isoweekday() != 1:
        raise ValueError("Must be a Monday.")
    return value


Monday = Annotated[date, AfterValidator(_require_monday)]


class ProgressRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    done: int
    total: int  # skipped activities don't count


class GoalWrite(BaseModel):
    title: ShortText
    description: OptionalLongText = None
    target_date: date | None = None
    status: GoalStatus = "active"


class GoalRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    description: str | None
    target_date: date | None
    status: GoalStatus


class GoalWithProgress(GoalRead):
    progress: ProgressRead


class SkillTargetWrite(BaseModel):
    target_level: int = Field(ge=1, le=5)


class SkillTargetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    skill_id: UUID
    name: str
    target_level: int
    current_level: int | None
    # Null when the skill hasn't been assessed: unknown is not level 0.
    gap: int | None


class MilestoneWrite(BaseModel):
    title: ShortText
    due_on: date


class MilestoneRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    due_on: date


class ActivityWrite(BaseModel):
    title: ShortText
    skill_id: UUID | None = None
    week_of: Monday | None = None
    estimated_minutes: int | None = Field(default=None, ge=1, le=10080)


class ActivityStatusWrite(BaseModel):
    status: ActivityStatus


class ActivityRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    skill_id: UUID | None
    week_of: date | None
    estimated_minutes: int | None
    status: ActivityStatus
    completed_at: datetime | None


class MilestoneWithActivities(MilestoneRead):
    progress: ProgressRead
    activities: list[ActivityRead]


class GoalDetail(GoalWithProgress):
    skills: list[SkillTargetRead]
    milestones: list[MilestoneWithActivities]
