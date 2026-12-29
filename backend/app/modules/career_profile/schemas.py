from datetime import date
from typing import Annotated, Self
from uuid import UUID
from zoneinfo import available_timezones

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
    StringConstraints,
    model_validator,
)


def _blank_to_none(value: object) -> object:
    # Forms send "" for an empty field; store "no value" one way only.
    return None if isinstance(value, str) and not value.strip() else value


def _check_timezone(value: str) -> str:
    if value not in available_timezones():
        raise ValueError("Choose a time zone from the list, such as Asia/Ho_Chi_Minh.")
    return value


ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]
OptionalShortText = Annotated[ShortText | None, BeforeValidator(_blank_to_none)]
OptionalLongText = Annotated[
    Annotated[str, StringConstraints(strip_whitespace=True, max_length=5000)] | None,
    BeforeValidator(_blank_to_none),
]
Timezone = Annotated[str, AfterValidator(_check_timezone)]


class ProfileWrite(BaseModel):
    career_direction: ShortText
    summary: OptionalLongText = None
    learning_style: OptionalShortText = None
    planning_horizon_months: int = Field(ge=1, le=60)
    weekly_minutes: int = Field(ge=0, le=7 * 24 * 60)
    timezone: Timezone


class ProfileRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    career_direction: str
    summary: str | None
    learning_style: str | None
    planning_horizon_months: int
    weekly_minutes: int
    timezone: str


class ExperienceWrite(BaseModel):
    title: ShortText
    company: OptionalShortText = None
    started_on: date
    ended_on: date | None = None
    description: OptionalLongText = None

    @model_validator(mode="after")
    def check_dates(self) -> Self:
        if self.ended_on and self.ended_on < self.started_on:
            raise ValueError("The end date can't be before the start date.")
        return self


class ExperienceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    company: str | None
    started_on: date
    ended_on: date | None
    description: str | None
