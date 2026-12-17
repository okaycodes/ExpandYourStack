from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import create_app
from tests.helpers import FakeGoalSkillSuggestionProvider


def test_delete_inactive_goal_cascades_retained_steps_and_survives_restart(tmp_path):
    database = tmp_path / 'delete.db'
    app = create_app(database_path=database, goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app) as client:
        profile = client.get('/profile').text
        client.post('/goals', data={'goal': 'Learn Node.js'})
        client.delete('/goal/skills/33')
        client.post('/goals/1/activate')
        with app.state.database_engine.connect() as connection:
            assert connection.execute(text('SELECT count(*) FROM learning_path_steps WHERE path_id = 2')).scalar_one() == 2
        response = client.post('/goals/2/delete', follow_redirects=False)
        assert response.status_code == 303
        assert response.headers['location'] == '/goals?notice=deleted'
        assert 'Goal deleted.' in client.get(response.headers['location']).text
        assert client.get('/profile').text == profile
        assert 'FastAPI' in client.get('/').text
        with app.state.database_engine.connect() as connection:
            for table in ('goals', 'learning_paths', 'learning_path_steps', 'goal_requirement_sets', 'goal_skills'):
                column = 'id' if table == 'goals' else 'path_id' if table == 'learning_path_steps' else 'goal_id'
                assert connection.execute(text(f'SELECT count(*) FROM {table} WHERE {column} = 2')).scalar_one() == 0
            assert connection.execute(text('PRAGMA foreign_key_check')).all() == []
    with TestClient(create_app(database_path=database)) as client:
        assert 'Learn Node.js' not in client.get('/goals').text
        assert 'FastAPI' in client.get('/').text


def test_delete_rejects_active_stale_invalid_unknown_and_foreign_goals(tmp_path):
    app = create_app(database_path=tmp_path / 'guards.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app) as client:
        client.post('/goals', data={'goal': 'Learn Node.js'})
        client.post('/goals/1/activate')
        with app.state.database_engine.begin() as connection:
            connection.execute(text('INSERT INTO learner_profiles (id) VALUES (99)'))
            connection.execute(text("INSERT INTO goals VALUES (999, 99, 'Foreign goal')"))
        before = client.get('/goals').text
        for reference in ('1', '0', '-1', 'unknown', '999', '777', '9223372036854775808', '9' * 4301):
            for headers in ({}, {'HX-Request': 'true'}):
                response = client.post(f'/goals/{reference}/delete', headers=headers)
                assert response.status_code == 422
                assert ('Make another goal active' if reference == '1' else 'unavailable') in response.text
                assert 'Goal deleted.' not in response.text
                assert client.get('/goals').text == before


def test_delete_failure_rolls_back_real_cascade_and_allows_retry(tmp_path):
    app = create_app(database_path=tmp_path / 'failure.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app) as client:
        client.post('/goals', data={'goal': 'Learn Node.js'})
        client.post('/goals/1/activate')
        with app.state.database_engine.begin() as connection:
            connection.execute(text("CREATE TRIGGER fail_step_delete BEFORE DELETE ON learning_path_steps WHEN OLD.path_id = 2 BEGIN SELECT RAISE(ABORT, 'blocked'); END"))
        for headers in ({}, {'HX-Request': 'true'}):
            response = client.post('/goals/2/delete', headers=headers)
            assert response.status_code == 503
            assert 'Could not delete your goal. Please try again.' in response.text
            assert 'Goal deleted.' not in response.text
            with app.state.database_engine.connect() as connection:
                assert connection.execute(text('SELECT count(*) FROM learning_path_steps WHERE path_id = 2')).scalar_one() == 2
                assert connection.execute(text('SELECT count(*) FROM goal_skills WHERE goal_id = 2')).scalar_one() == 1
                assert connection.execute(text('SELECT count(*) FROM goals')).scalar_one() == 2
        with app.state.database_engine.begin() as connection:
            connection.execute(text('DROP TRIGGER fail_step_delete'))
        response = client.post('/goals/2/delete', headers={'HX-Request': 'true'})
        assert response.status_code == 200
        assert 'Goal deleted.' in response.text


def test_inactive_delete_confirmation_cancel_and_pending_controls(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'ui.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))) as client:
        client.post('/goals', data={'goal': 'Learn Node.js'})
        page = client.get('/goals').text
        assert '/goals/1/delete' in page
        assert '/goals/2/delete' not in page
        assert 'Delete goal “Build a task-tracker REST API with Python/FastAPI”?' in page
        assert 'path and related history will be permanently removed' in page
        assert 'Deleting goal…' in page
        assert 'onclick="this.closest(\'dialog\').close()"' in page
        assert 'oncancel=' in page
        assert client.get('/goals').text == page


def test_recreating_same_goal_with_reused_id_keeps_only_new_requirements(tmp_path):
    provider = FakeGoalSkillSuggestionProvider([33])
    app = create_app(database_path=tmp_path / 'reuse.db', goal_skill_suggestion_provider=provider)
    with TestClient(app) as client:
        goal = {'goal': 'Learn Node.js'}
        client.post('/goals', data=goal)
        client.post('/goals/1/activate')
        assert client.post('/goals/2/delete', follow_redirects=False).status_code == 303
        provider.result = [75]
        client.post('/goals', data=goal)
        with app.state.database_engine.connect() as connection:
            assert connection.scalars(text('SELECT skill_id FROM goal_skills WHERE goal_id = 2')).all() == [75]


def test_upgrade_removes_only_orphaned_goal_skills(tmp_path):
    from alembic import command
    from alembic.config import Config
    from app.core.database import PROJECT_ROOT, create_database_engine
    from app.core.migrations import upgrade_database

    engine = create_database_engine(tmp_path / 'legacy.db')
    config = Config(str(PROJECT_ROOT / 'alembic.ini'))
    with engine.begin() as connection:
        config.attributes['connection'] = connection
        command.upgrade(config, '0011_readiness_quiz_results')
        connection.execute(text('INSERT INTO learner_profiles (id) VALUES (1)'))
        connection.execute(text("INSERT INTO goals VALUES (1, 1, 'Learn Python')"))
        connection.execute(text('INSERT INTO goal_requirement_sets VALUES (1)'))
        connection.execute(text('INSERT INTO goal_skills VALUES (1, 75), (2, 33)'))

    upgrade_database(engine)
    with engine.begin() as connection:
        skills = text('SELECT goal_id, skill_id FROM goal_skills')
        assert connection.execute(skills).all() == [(1, 75)]
        connection.execute(text('DELETE FROM goals WHERE id = 1'))
        assert connection.execute(skills).all() == []
        assert connection.exec_driver_sql('PRAGMA foreign_key_check').all() == []
    engine.dispose()
