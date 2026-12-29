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


class Goal(Base):
    __tablename__ = "goals"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str | None] = mapped_column(Text)
    target_date: Mapped[date | None]
    status: Mapped[str] = mapped_column(Text, server_default="active")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint("status IN ('active', 'paused', 'completed')", name="status"),
    )


class GoalSkill(Base):
    """The level of a skill that a goal needs."""

    __tablename__ = "goal_skills"

    goal_id: Mapped[UUID] = mapped_column(
        ForeignKey("goals.id", ondelete="CASCADE"), primary_key=True
    )
    # No CASCADE: deleting a skill must not silently change a goal. The check is
    # deferred because deleting an account removes its skills and goals together.
    skill_id: Mapped[UUID] = mapped_column(
        ForeignKey("skills.id", deferrable=True, initially="DEFERRED"),
        primary_key=True,
        index=True,
    )
    target_level: Mapped[int] = mapped_column(SmallInteger)

    __table_args__ = (
        CheckConstraint("target_level BETWEEN 1 AND 5", name="target_level"),
    )


class Milestone(Base):
    __tablename__ = "milestones"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    goal_id: Mapped[UUID] = mapped_column(
        ForeignKey("goals.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(Text)
    due_on: Mapped[date]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    milestone_id: Mapped[UUID] = mapped_column(
        ForeignKey("milestones.id", ondelete="CASCADE"), index=True
    )
    skill_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("skills.id", ondelete="SET NULL"), index=True
    )
    title: Mapped[str] = mapped_column(Text)
    week_of: Mapped[date | None]  # the week's Monday; None means not planned yet
    estimated_minutes: Mapped[int | None]
    status: Mapped[str] = mapped_column(Text, server_default="todo")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint("status IN ('todo', 'done', 'skipped')", name="status"),
        CheckConstraint(
            "(status = 'done') = (completed_at IS NOT NULL)", name="completed_at"
        ),
        CheckConstraint("extract(isodow FROM week_of) = 1", name="week_of"),
        CheckConstraint(
            "estimated_minutes BETWEEN 1 AND 10080", name="estimated_minutes"
        ),
    )
