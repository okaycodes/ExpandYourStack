"""Preserve the current objective as an owned, selected goal."""
from alembic import op
import sqlalchemy as sa

revision = '0003_owned_goals'
down_revision = '0002_goal_requirements'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table('goals',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('learner_profile_id', sa.Integer(), sa.ForeignKey('learner_profiles.id', ondelete='CASCADE'), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.UniqueConstraint('id', 'learner_profile_id'))
    op.execute('INSERT INTO goals (id, learner_profile_id, description) SELECT id, id, goal FROM learner_profiles')
    with op.batch_alter_table('learner_profiles') as batch:
        batch.add_column(sa.Column('active_goal_id', sa.Integer(), nullable=True))
        batch.drop_column('goal')
        batch.create_foreign_key('fk_profile_active_owned_goal', 'goals', ['active_goal_id', 'id'], ['id', 'learner_profile_id'])
    op.execute('UPDATE learner_profiles SET active_goal_id = id')
    with op.batch_alter_table('goal_requirement_sets') as batch:
        batch.alter_column('learner_profile_id', new_column_name='goal_id')
        # The existing unnamed foreign key is replaced using a naming convention below.
    with op.batch_alter_table('goal_requirement_sets', naming_convention={'fk': 'fk_%(table_name)s_%(column_0_name)s'}) as batch:
        batch.drop_constraint('fk_goal_requirement_sets_goal_id', type_='foreignkey')
        batch.create_foreign_key('fk_requirement_goal', 'goals', ['goal_id'], ['id'], ondelete='CASCADE')
    with op.batch_alter_table('goal_skills', naming_convention={'fk': 'fk_%(table_name)s_%(column_0_name)s'}) as batch:
        batch.drop_constraint('fk_goal_skills_learner_profile_id', type_='foreignkey')
        batch.alter_column('learner_profile_id', new_column_name='goal_id')
        batch.create_foreign_key('fk_goal_skill_set', 'goal_requirement_sets', ['goal_id'], ['goal_id'], ondelete='CASCADE')


def downgrade():
    raise NotImplementedError('Restoring the previous schema would discard saved goals')
