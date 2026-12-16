"""Retain the reason a requested AI exercise used local practice."""
from alembic import op
import sqlalchemy as sa

revision = "0006_practice_fallback_reason"
down_revision = "0005_practice_challenges"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("practice_challenges", sa.Column("fallback_reason", sa.String(), nullable=True))


def downgrade():
    op.drop_column("practice_challenges", "fallback_reason")
