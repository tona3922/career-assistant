from datetime import date, datetime
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    SmallInteger,
    Text,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class CareerProfile(Base):
    __tablename__ = "career_profiles"

    # The user's ID is also the primary key, so a user can't have two profiles.
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    career_direction: Mapped[str] = mapped_column(Text)
    summary: Mapped[str | None] = mapped_column(Text)
    learning_style: Mapped[str | None] = mapped_column(Text)
    planning_horizon_months: Mapped[int] = mapped_column(
        SmallInteger, server_default="6"
    )
    weekly_minutes: Mapped[int] = mapped_column(server_default="360")
    timezone: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "planning_horizon_months BETWEEN 1 AND 60", name="planning_horizon_months"
        ),
        CheckConstraint("weekly_minutes BETWEEN 0 AND 10080", name="weekly_minutes"),
    )


class WorkExperience(Base):
    __tablename__ = "work_experiences"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(Text)
    company: Mapped[str | None] = mapped_column(Text)
    started_on: Mapped[date]
    ended_on: Mapped[date | None]  # None means current
    description: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint("ended_on IS NULL OR ended_on >= started_on", name="dates"),
    )
