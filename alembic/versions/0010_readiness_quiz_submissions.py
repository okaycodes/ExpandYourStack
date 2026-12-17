"""Add submitted-answer storage to readiness quizzes."""
from alembic import op
import sqlalchemy as sa

revision = "0010_readiness_quiz_submissions"
down_revision = "0009_readiness_quizzes"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("readiness_quizzes", sa.Column("submission_json", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("readiness_quizzes", "submission_json")
