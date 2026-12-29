"""create skills and assessments

Revision ID: 804d4101cc14
Revises: 026711560d3a
Create Date: 2026-12-29 23:58:19.337362
"""

import sqlalchemy as sa
from alembic import op

revision: str = "804d4101cc14"
down_revision: str | None = "026711560d3a"
branch_labels: str | None = None
depends_on: str | None = None


def upgrade() -> None:
    op.create_table(
        "skills",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("category", sa.Text(), nullable=True),
        sa.Column("archived_at", sa.DateTime(timezone=True), nullable=True),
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
            "kind IN ('technical', 'soft')", name=op.f("ck_skills_kind")
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            name=op.f("fk_skills_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_skills")),
    )
    op.create_index(
        "uq_skills_user_id_name_lower",
        "skills",
        ["user_id", sa.literal_column("lower(name)")],
        unique=True,
    )
    op.create_table(
        "skill_assessments",
        sa.Column("id", sa.Uuid(), server_default=sa.text("uuidv7()"), nullable=False),
        sa.Column("skill_id", sa.Uuid(), nullable=False),
        sa.Column("level", sa.SmallInteger(), nullable=False),
        sa.Column("confidence", sa.SmallInteger(), nullable=False),
        sa.Column("evidence", sa.Text(), nullable=True),
        sa.Column(
            "assessed_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "confidence BETWEEN 1 AND 5", name=op.f("ck_skill_assessments_confidence")
        ),
        sa.CheckConstraint(
            "level BETWEEN 0 AND 5", name=op.f("ck_skill_assessments_level")
        ),
        sa.ForeignKeyConstraint(
            ["skill_id"],
            ["skills.id"],
            name=op.f("fk_skill_assessments_skill_id_skills"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_skill_assessments")),
    )
    op.create_index(
        "ix_skill_assessments_skill_id_assessed_at",
        "skill_assessments",
        ["skill_id", "assessed_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(
        "ix_skill_assessments_skill_id_assessed_at", table_name="skill_assessments"
    )
    op.drop_table("skill_assessments")
    op.drop_index("uq_skills_user_id_name_lower", table_name="skills")
    op.drop_table("skills")
