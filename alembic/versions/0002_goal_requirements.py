"""Persist the current goal's direct skills."""

from alembic import op
import sqlalchemy as sa

revision = "0002_goal_requirements"
down_revision = "0001_learner_profile"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "goal_requirement_sets",
        sa.Column("learner_profile_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["learner_profile_id"],
            ["learner_profiles.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("learner_profile_id"),
    )
    op.create_table(
        "goal_skills",
        sa.Column("learner_profile_id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["learner_profile_id"],
            ["goal_requirement_sets.learner_profile_id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("learner_profile_id", "skill_id"),
    )


def downgrade() -> None:
    op.drop_table("goal_skills")
    op.drop_table("goal_requirement_sets")
