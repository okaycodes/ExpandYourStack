"""Persist local practice and ordered instructions."""
from alembic import op
import sqlalchemy as sa
revision = "0005_practice_challenges"
down_revision = "0004_learning_path_identities"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("learning_path_steps", recreate="always") as batch:
        batch.add_column(sa.Column("incarnation", sa.String(), nullable=False,
            server_default=sa.text("(lower(hex(randomblob(16))))")))
        batch.create_unique_constraint("uq_step_incarnation", ["id", "incarnation"])
    op.create_table("practice_challenges",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("step_id", sa.Integer(), nullable=False),
        sa.Column("step_incarnation", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(["step_id", "step_incarnation"],
            ["learning_path_steps.id", "learning_path_steps.incarnation"], ondelete="CASCADE"),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("introduction", sa.String(), nullable=False),
        sa.Column("expected_outcome", sa.String(), nullable=False),
        sa.Column("estimated_minutes", sa.Integer(), nullable=False),
        sa.Column("source", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.CheckConstraint("estimated_minutes > 0"))
    op.create_table("challenge_tasks",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("challenge_id", sa.Integer(), sa.ForeignKey("practice_challenges.id", ondelete="CASCADE"), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("instruction", sa.String(), nullable=False),
        sa.UniqueConstraint("challenge_id", "position"))


def downgrade():
    op.drop_table("challenge_tasks")
    op.drop_table("practice_challenges")
    with op.batch_alter_table("learning_path_steps") as batch:
        batch.drop_constraint("uq_step_incarnation", type_="unique")
        batch.drop_column("incarnation")
