"""Persist AI-generated readiness quizzes."""
from alembic import op
import sqlalchemy as sa

revision = "0009_readiness_quizzes"
down_revision = "0008_challenge_task_completion"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "readiness_quizzes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("step_id", sa.Integer(), nullable=False),
        sa.Column("step_incarnation", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(
            ["step_id", "step_incarnation"],
            ["learning_path_steps.id", "learning_path_steps.incarnation"],
            ondelete="CASCADE",
        ),
    )
    op.create_table(
        "readiness_quiz_questions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("quiz_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("level", sa.String(), nullable=False),
        sa.Column("prompt", sa.Text(), nullable=False),
        sa.Column("options_json", sa.Text(), nullable=False),
        sa.Column("correct_option", sa.String(), nullable=False),
        sa.Column("explanation", sa.Text(), nullable=False),
        sa.ForeignKeyConstraint(["quiz_id"], ["readiness_quizzes.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("quiz_id", "position"),
    )


def downgrade():
    op.drop_table("readiness_quiz_questions")
    op.drop_table("readiness_quizzes")
