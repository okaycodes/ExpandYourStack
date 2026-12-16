"""Retain each challenge task's independently reported completion."""
from alembic import op
import sqlalchemy as sa

revision = "0008_challenge_task_completion"
down_revision = "0007_repair_step_incarnations"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("challenge_tasks", sa.Column("done", sa.Boolean(), nullable=False, server_default=sa.false()))


def downgrade():
    op.drop_column("challenge_tasks", "done")
