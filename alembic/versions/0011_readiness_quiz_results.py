"""Persist scored readiness quiz results."""
from alembic import op
import sqlalchemy as sa

revision = "0011_readiness_quiz_results"
down_revision = "0010_readiness_quiz_submissions"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "readiness_quiz_results",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("quiz_id", sa.Integer(), sa.ForeignKey("readiness_quizzes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("answers_json", sa.Text(), nullable=False),
        sa.Column("total_correct", sa.Integer(), nullable=False),
        sa.Column("level_scores_json", sa.Text(), nullable=False),
        sa.Column("ready", sa.Boolean(), nullable=False),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.current_timestamp()),
        sa.UniqueConstraint("quiz_id"),
    )


def downgrade():
    op.drop_table("readiness_quiz_results")
