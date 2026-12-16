from fastapi.testclient import TestClient
from app.main import create_app
from tests.helpers import LearningPathParser, SkillTableParser
from tests.features.agent.test_coach import recommendation


def test_fresh_goals_destination_survives_restart(tmp_path):
    path = tmp_path / 'goals.db'
    for _ in range(2):
        with TestClient(create_app(database_path=path)) as client:
            page = client.get('/goals')
            assert page.status_code == 200
            assert page.text.count('Build a task-tracker REST API with Python/FastAPI') == 1
            assert 'Active goal' in page.text
            assert 'aria-current="page"' in page.text
            fragment = client.get('/goals', headers={'HX-Request': 'true'})
            assert '<html' not in fragment.text
            assert 'Active goal' in fragment.text


def test_previous_database_preserves_edited_goal_requirements_and_profile(tmp_path):
    from alembic import command
    from alembic.config import Config
    from app.core.database import create_database_engine, PROJECT_ROOT
    from sqlalchemy import text

    path = tmp_path / 'legacy.db'
    engine = create_database_engine(path)
    config = Config(str(PROJECT_ROOT / 'alembic.ini'))
    with engine.begin() as connection:
        config.attributes['connection'] = connection
        command.upgrade(config, '0002_goal_requirements')
        connection.execute(text("INSERT INTO learner_profiles VALUES (42, 'Learn Docker')"))
        connection.execute(text("INSERT INTO profile_skills VALUES (42, 7, 'Expert', 9)"))
        connection.execute(text('INSERT INTO goal_requirement_sets VALUES (42)'))
        connection.execute(text('INSERT INTO goal_skills VALUES (42, 75)'))
    engine.dispose()
    for _ in range(2):
        with TestClient(create_app(database_path=path)) as client:
            assert 'Learn Docker' in client.get('/goals').text
            profile = client.get('/profile')
            assert profile.status_code == 200
            skills = SkillTableParser()
            skills.feed(profile.text)
            assert skills.rows == ['JavaScript Expert 9 years']

            # The manual Python selection differs from the Docker goal text.
            # Every workspace must consume that saved selection after upgrade/restart.
            graph = client.get('/skill-gap-analysis')
            assert graph.status_code == 200
            assert 'Learn Docker' in graph.text
            assert 'aria-label="Inspect Python"' in graph.text
            assert 'aria-label="Inspect Docker"' not in graph.text
            assert 'Direct goal skill' in graph.text
            for destination in ('/', '/learning-path'):
                response = client.get(destination)
                assert response.status_code == 200
                path_view = LearningPathParser()
                path_view.feed(response.text)
                assert path_view.steps == [('Python', 'Active')]
                assert '0 / 1 completed' in response.text
            coach = client.get('/ai-learning-coach')
            assert 'Learn Docker' in coach.text
            assert '0 of 1 completed' in coach.text
            assert recommendation(coach) == 'Python'
            assert recommendation(client.get('/')) == 'Python'
            with client.app.state.database_engine.connect() as connection:
                assert connection.execute(text('SELECT id, active_goal_id FROM learner_profiles')).one() == (42, 42)
                assert connection.execute(text('SELECT id, learner_profile_id, description FROM goals')).one() == (42, 42, 'Learn Docker')
                assert connection.execute(text('SELECT goal_id, skill_id FROM goal_skills')).all() == [(42, 75)]
                assert connection.execute(text('SELECT proficiency_level, years_experience FROM profile_skills')).one() == ('Expert', 9)


def test_goal_ownership_is_enforced_by_database(tmp_path):
    import pytest
    from sqlalchemy import text
    from sqlalchemy.exc import IntegrityError
    with TestClient(create_app(database_path=tmp_path / 'ownership.db')) as client:
        with client.app.state.database_engine.begin() as connection:
            connection.execute(text('INSERT INTO learner_profiles (id) VALUES (99)'))
            connection.execute(text("INSERT INTO goals (id, learner_profile_id, description) VALUES (99, 99, 'Other learner')"))
        with pytest.raises(IntegrityError):
            with client.app.state.database_engine.begin() as connection:
                connection.execute(text('UPDATE learner_profiles SET active_goal_id = 99 WHERE id = 1'))


def test_migration_preserves_intentionally_empty_requirements(tmp_path):
    from alembic import command
    from alembic.config import Config
    from app.core.database import create_database_engine, PROJECT_ROOT
    from sqlalchemy import text
    path = tmp_path / 'empty.db'
    engine = create_database_engine(path)
    config = Config(str(PROJECT_ROOT / 'alembic.ini'))
    with engine.begin() as connection:
        config.attributes['connection'] = connection
        command.upgrade(config, '0002_goal_requirements')
        connection.execute(text("INSERT INTO learner_profiles VALUES (42, 'My empty goal')"))
        connection.execute(text('INSERT INTO goal_requirement_sets VALUES (42)'))
    engine.dispose()
    for _ in range(2):
        with TestClient(create_app(database_path=path)) as client:
            assert 'My empty goal' in client.get('/goals').text
            assert 'No goal requirements' in client.get('/learning-path').text
            with client.app.state.database_engine.connect() as connection:
                assert connection.execute(text('SELECT goal_id FROM goal_requirement_sets')).all() == [(42,)]
                assert connection.execute(text('SELECT * FROM goal_skills')).all() == []
