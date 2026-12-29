"""create career profiles and work experiences

Revision ID: 026711560d3a
Revises: 0927828be17e
Create Date: 2026-12-29 23:39:10.351151
"""

import sqlalchemy as sa
from alembic import op

revision: str = "026711560d3a"
down_revision: str | None = "0927828be17e"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "career_profiles",
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("career_direction", sa.Text(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("learning_style", sa.Text(), nullable=True),
        sa.Column(
            "planning_horizon_months",
            sa.SmallInteger(),
            server_default="6",
            nullable=False,
        ),
        sa.Column("weekly_minutes", sa.Integer(), server_default="360", nullable=False),
        sa.Column("timezone", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "planning_horizon_months BETWEEN 1 AND 60",
            name=op.f("ck_career_profiles_planning_horizon_months"),
        ),
        sa.CheckConstraint(
            "weekly_minutes BETWEEN 0 AND 10080",
            name=op.f("ck_career_profiles_weekly_minutes"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_career_profiles_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("user_id", name=op.f("pk_career_profiles")),
    )
    op.create_table(
        "work_experiences",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("company", sa.Text(), nullable=True),
        sa.Column("started_on", sa.Date(), nullable=False),
        sa.Column("ended_on", sa.Date(), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "ended_on IS NULL OR ended_on >= started_on",
            name=op.f("ck_work_experiences_dates"),
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_work_experiences_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_work_experiences")),
    )
    op.create_index(
        op.f("ix_work_experiences_user_id"),
        "work_experiences",
        ["user_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_work_experiences_user_id"), table_name="work_experiences")
    op.drop_table("work_experiences")
    op.drop_table("career_profiles")
