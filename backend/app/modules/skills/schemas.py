from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.core.schemas import OptionalLongText, OptionalShortText, ShortText

SkillKind = Literal["technical", "soft"]


class AssessmentWrite(BaseModel):
    level: int = Field(ge=0, le=5)
    confidence: int = Field(ge=1, le=5)
    evidence: OptionalLongText = None


class AssessmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    level: int
    confidence: int
    evidence: str | None
    assessed_at: datetime


class SkillWrite(BaseModel):
    name: ShortText
    kind: SkillKind
    category: OptionalShortText = None


class SkillCreate(SkillWrite):
    assessment: AssessmentWrite | None = None


class SkillRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    kind: SkillKind
    category: str | None
    archived_at: datetime | None


class SkillWithLevel(SkillRead):
    # The latest assessment, or null when the skill hasn't been assessed.
    current: AssessmentRead | None


class SkillWithHistory(SkillRead):
    # Newest first, so the first one is the current level.
    assessments: list[AssessmentRead]
