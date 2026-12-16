"""Give each goal and effective requirement durable path identities."""
import json
from pathlib import Path

from alembic import context, op
import sqlalchemy as sa

revision = "0004_learning_path_identities"
down_revision = "0003_owned_goals"
branch_labels = None
depends_on = None


def upgrade():
    paths = op.create_table(
        "learning_paths",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("goal_id", sa.Integer(), sa.ForeignKey("goals.id", ondelete="CASCADE"), nullable=False, unique=True),
    )
    steps = op.create_table(
        "learning_path_steps",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("path_id", sa.Integer(), sa.ForeignKey("learning_paths.id", ondelete="CASCADE"), nullable=False),
        sa.Column("skill_id", sa.Integer(), nullable=False),
        sa.UniqueConstraint("path_id", "skill_id"),
    )
    # Read the data format directly so this historical migration does not depend
    # on evolving application services. Startup supplies the configured catalog.
    catalog_path = Path(context.config.attributes.get(
        "skill_catalog_path", Path(__file__).resolve().parents[2] / "skills.json"
    ))
    parents = {item["id"]: item["parent_id"] for item in json.loads(catalog_path.read_text())}
    connection = op.get_bind()
    for goal_id in connection.execute(sa.text("SELECT id FROM goals")).scalars().all():
        path_id = connection.execute(paths.insert().values(goal_id=goal_id)).inserted_primary_key[0]
        required = set()
        for skill_id in connection.execute(sa.text("SELECT skill_id FROM goal_skills WHERE goal_id = :goal"), {"goal": goal_id}).scalars():
            visited = set()
            while skill_id is not None:
                if skill_id in visited:
                    raise ValueError("Skill catalog contains a parent cycle")
                visited.add(skill_id)
                required.add(skill_id)
                skill_id = parents[skill_id]
        if required:
            connection.execute(steps.insert(), [{"path_id": path_id, "skill_id": skill_id} for skill_id in sorted(required)])


def downgrade():
    op.drop_table("learning_path_steps")
    op.drop_table("learning_paths")
