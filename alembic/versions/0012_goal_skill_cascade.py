"""Restore the goal skill cascade lost during the 0003 column rename."""
from alembic import op
import sqlalchemy as sa

revision = "0012_goal_skill_cascade"
down_revision = "0011_readiness_quiz_results"
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        DELETE FROM goal_skills
        WHERE NOT EXISTS (
            SELECT 1 FROM goal_requirement_sets
            WHERE goal_requirement_sets.goal_id = goal_skills.goal_id
        )
    """)
    for key in sa.inspect(op.get_bind()).get_foreign_keys("goal_skills"):
        if (key["referred_table"] == "goal_requirement_sets"
                and key["constrained_columns"] == ["goal_id"]
                and key["options"].get("ondelete") == "CASCADE"):
            return
    with op.batch_alter_table("goal_skills") as batch:
        batch.create_foreign_key(
            "fk_goal_skill_set", "goal_requirement_sets", ["goal_id"], ["goal_id"],
            ondelete="CASCADE",
        )


def downgrade():
    # Restore the former schema. Deleted orphan rows cannot be reconstructed.
    keys = sa.inspect(op.get_bind()).get_foreign_keys("goal_skills")
    if not any(key["name"] == "fk_goal_skill_set" for key in keys):
        return  # Keep a pre-existing cascade with a different name.
    with op.batch_alter_table("goal_skills") as batch:
        batch.drop_constraint("fk_goal_skill_set", type_="foreignkey")
