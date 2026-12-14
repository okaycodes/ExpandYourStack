"""Create the single learner profile and profile skills."""

from alembic import op
import sqlalchemy as sa

revision = "0001_learner_profile"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "learner_profiles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("goal", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "profile_skills",
        sa.Column("profile_id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.Integer(), nullable=False),
        sa.Column("proficiency_level", sa.String(length=20), nullable=False),
        sa.Column("years_experience", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "proficiency_level IN ('Basic', 'Intermediate', 'Advanced', 'Expert')",
            name="ck_profile_skills_proficiency_level",
        ),
        sa.CheckConstraint(
            "years_experience >= 0", name="ck_profile_skills_nonnegative_years"
        ),
        sa.ForeignKeyConstraint(
            ["profile_id"], ["learner_profiles.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("profile_id", "skill_id"),
    )


def downgrade() -> None:
    op.drop_table("profile_skills")
    op.drop_table("learner_profiles")
