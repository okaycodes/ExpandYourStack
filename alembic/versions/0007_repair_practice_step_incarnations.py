"""Repair databases that applied 0005 before step incarnations were added.

Corrected 0005 installations already have this schema. Keep both upgrade paths
compatible without replaying an applied migration or replacing learner data.
"""
from alembic import op
import sqlalchemy as sa

revision = "0007_repair_step_incarnations"
down_revision = "0006_practice_fallback_reason"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    inspector = sa.inspect(connection)
    if "incarnation" not in {column["name"] for column in inspector.get_columns("learning_path_steps")}:
        with op.batch_alter_table("learning_path_steps", recreate="always") as batch:
            batch.add_column(sa.Column(
                "incarnation", sa.String(), nullable=False,
                server_default=sa.text("(lower(hex(randomblob(16))))"),
            ))
            batch.create_unique_constraint("uq_step_incarnation", ["id", "incarnation"])

    if "step_incarnation" not in {column["name"] for column in inspector.get_columns("practice_challenges")}:
        op.add_column("practice_challenges", sa.Column("step_incarnation", sa.String(), nullable=True))
        connection.execute(sa.text("""
            UPDATE practice_challenges SET step_incarnation = (
                SELECT incarnation FROM learning_path_steps
                WHERE learning_path_steps.id = practice_challenges.step_id
            )
        """))
        convention = {"fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s"}
        with op.batch_alter_table(
            "practice_challenges", naming_convention=convention,
            table_args=(sa.CheckConstraint("estimated_minutes > 0", name="ck_practice_positive_duration"),),
        ) as batch:
            for foreign_key in inspector.get_foreign_keys("practice_challenges"):
                if foreign_key["constrained_columns"] == ["step_id"]:
                    batch.drop_constraint(
                        foreign_key["name"] or "fk_practice_challenges_step_id_learning_path_steps",
                        type_="foreignkey",
                    )
            batch.alter_column("step_incarnation", existing_type=sa.String(), nullable=False)
            batch.create_foreign_key(
                "fk_practice_challenges_step_incarnation", "learning_path_steps",
                ["step_id", "step_incarnation"], ["id", "incarnation"], ondelete="CASCADE",
            )


def downgrade():
    # This repair aligns old installations with corrected 0005. At 0006 that
    # corrected schema is still valid; removing columns would break its downgrade.
    pass
