from fastapi.testclient import TestClient
from app.main import create_app


def test_local_practice_saved_in_coach_and_restart(tmp_path):
    db = tmp_path / 'practice.db'
    with TestClient(create_app(database_path=db)) as client:
        assert 'Build a Python task list' not in client.get('/').text
        response = client.post('/agent/practice', data={'return_to': '/'})
        assert response.status_code == 200
        assert 'Local challenge' in response.text
        assert 'Build a Python task list' in response.text
        assert 'Build a Python task list' in client.get('/ai-learning-coach').text
        response = client.post('/agent/practice', data={'return_to': '/ai-learning-coach'}, headers={'HX-Request': 'true'})
        assert response.status_code == 200
        assert 'Build a Python task list' in response.text
        assert '<html' not in response.text
    with TestClient(create_app(database_path=db)) as client:
        assert 'Build a Python task list' in client.get('/ai-learning-coach').text
        assert 'Build a Python task list' not in client.get('/').text


def test_demo_catalog_practices_each_active_skill_and_keeps_order(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'demo.db')) as client:
        for skill, title in [(75, 'Build a Python task list'), (221, 'Define a task service contract'), (377, 'Design a task resource API'), (430, 'Serve tasks with FastAPI'), (92, 'Query task data with SQL'), (277, 'Persist tasks in SQLite'), (386, 'Review task tracker quality'), (414, 'Automate task API checks'), (13, 'Package a task service with Docker')]:
            response = client.post('/agent/practice')
            assert title in response.text
            assert '<ol>' in response.text
            client.post(f'/progress/{skill}')


def test_failed_save_rolls_back_tasks_and_keeps_saved_history(tmp_path):
    from sqlalchemy import text
    app = create_app(database_path=tmp_path / 'failure.db')
    with TestClient(app) as client:
        client.post('/agent/practice')
        with app.state.database_engine.begin() as connection:
            connection.execute(text("CREATE TRIGGER fail_task BEFORE INSERT ON challenge_tasks BEGIN SELECT RAISE(FAIL, 'disk failure'); END"))
        for headers in ({}, {'HX-Request': 'true'}):
            response = client.post('/agent/practice', headers=headers)
            assert 'Could not save your practice challenge' in response.text
            assert 'Build a Python task list' in response.text
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 1
            assert connection.scalar(text('SELECT count(*) FROM challenge_tasks')) == 3
        with app.state.database_engine.begin() as connection:
            connection.execute(text('DROP TRIGGER fail_task'))
        assert 'Could not save' not in client.post('/agent/practice').text


def test_repeated_generation_and_cascades_include_excluded_steps(tmp_path):
    from sqlalchemy import text
    app = create_app(database_path=tmp_path / 'cascade.db')
    with TestClient(app) as client:
        client.post('/agent/practice')
        client.post('/agent/practice')
        client.delete('/goal/skills/430')
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 2
            assert connection.scalar(text('SELECT count(*) FROM challenge_tasks')) == 6
        # Delete via actual database parent relationship, including retained excluded steps.
        with app.state.database_engine.begin() as connection:
            connection.execute(text('DELETE FROM learning_paths'))
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 0
            assert connection.scalar(text('SELECT count(*) FROM challenge_tasks')) == 0


def test_no_active_step_is_recoverable(tmp_path):
    from tests.helpers import FakeGoalSkillSuggestionProvider
    from sqlalchemy import text
    app = create_app(database_path=tmp_path / 'empty.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app) as client:
        client.post('/profile/goal', data={'goal':'Build a Node.js service'})
        client.delete('/goal/skills/33')
        assert 'There is no Active step' in client.post('/agent/practice').text
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 0


def test_practice_pending_feedback_supports_ordinary_forms(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'pending.db')) as client:
        page = client.get('/ai-learning-coach').text
        assert 'onsubmit=' in page
        assert 'hx-disabled-elt="find button"' in page
        assert 'class="practice-pending"' in page


def test_commit_failure_preserves_history_and_allows_retry(tmp_path):
    from sqlalchemy import event, text
    app = create_app(database_path=tmp_path / 'commit.db')
    with TestClient(app) as client:
        client.post('/agent/practice')
        def fail_commit(connection):
            import sqlite3
            from sqlalchemy.exc import OperationalError
            raise OperationalError('COMMIT', {}, sqlite3.OperationalError('disk unavailable'))
        event.listen(app.state.database_engine, 'commit', fail_commit)
        try:
            response = client.post('/agent/practice', headers={'HX-Request':'true'})
            assert 'Could not save your practice challenge' in response.text
            assert 'Build a Python task list' in response.text
        finally:
            event.remove(app.state.database_engine, 'commit', fail_commit)
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 1
            assert connection.scalar(text('SELECT count(*) FROM challenge_tasks')) == 3
        assert 'Could not save' not in client.post('/agent/practice').text


def test_delete_inactive_goal_cascades_populated_excluded_history(tmp_path):
    from sqlalchemy import text
    from tests.helpers import FakeGoalSkillSuggestionProvider
    app = create_app(database_path=tmp_path / 'delete.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app) as client:
        client.post('/agent/practice')
        for skill in (75,221,377,430,92,277,414,13):
            client.delete(f'/goal/skills/{skill}')
        assert 'Build a Python task list' in client.get('/ai-learning-coach?goal_id=1&skill_id=75&challenge_id=1').text
        client.post('/goals', data={'goal':'Learn Node.js'})
        assert 'Build a Python task list' not in client.get('/ai-learning-coach').text
        client.post('/goals/1/delete')
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 0
            assert connection.scalar(text('SELECT count(*) FROM challenge_tasks')) == 0
            assert connection.scalar(text('SELECT count(*) FROM goals')) == 1
            assert connection.scalar(text('SELECT count(*) FROM profile_skills')) == 3


def test_practice_schema_enforces_parents_and_ordered_positions(tmp_path):
    import pytest
    from sqlalchemy import text, inspect
    from sqlalchemy.exc import IntegrityError
    app = create_app(database_path=tmp_path / 'schema.db')
    with TestClient(app) as client:
        client.post('/agent/practice')
        engine = app.state.database_engine
        inspector = inspect(engine)
        assert inspector.get_foreign_keys('practice_challenges')[0]['options']['ondelete'] == 'CASCADE'
        assert inspector.get_foreign_keys('challenge_tasks')[0]['options']['ondelete'] == 'CASCADE'
        with engine.connect() as connection:
            assert connection.execute(text('SELECT position FROM challenge_tasks ORDER BY position')).scalars().all() == [1,2,3]
        for statement in (
            "INSERT INTO challenge_tasks (challenge_id, position, instruction) VALUES (999,1,'orphan')",
            "INSERT INTO challenge_tasks (challenge_id, position, instruction) VALUES (1,1,'duplicate')",
            "INSERT INTO practice_challenges (step_id,step_incarnation,title,introduction,expected_outcome,estimated_minutes,source,created_at) VALUES (999,'missing','title','intro','outcome',10,'Local challenge',CURRENT_TIMESTAMP)"
        ):
            with pytest.raises(IntegrityError):
                with engine.begin() as connection:
                    connection.execute(text(statement))


def test_practice_upgrade_preserves_existing_learner_and_path_records(tmp_path):
    from alembic import command
    from alembic.config import Config
    from sqlalchemy import text
    from app.core.database import create_database_engine, PROJECT_ROOT
    from app.core.migrations import upgrade_database
    db = tmp_path / 'upgrade.db'
    with TestClient(create_app(database_path=db)) as client:
        client.post('/progress/75')
    engine = create_database_engine(db)
    try:
        config = Config(str(PROJECT_ROOT / 'alembic.ini'))
        with engine.begin() as connection:
            config.attributes['connection'] = connection
            command.downgrade(config, '0004_learning_path_identities')
        tables = ('learner_profiles','profile_skills','goals','goal_skills','learning_paths','learning_path_steps')
        with engine.connect() as connection:
            before = {table: connection.execute(text(f'SELECT * FROM {table} ORDER BY 1')).all() for table in tables}
        upgrade_database(engine)
        with engine.connect() as connection:
            after = {table: connection.execute(text(
                f'SELECT {"id, path_id, skill_id" if table == "learning_path_steps" else "*"} FROM {table} ORDER BY 1'
            )).all() for table in tables}
            assert after == before
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 0
            assert connection.scalar(text('SELECT count(*) FROM challenge_tasks')) == 0
    finally:
        engine.dispose()


def test_reused_parent_ids_cannot_receive_original_practice(tmp_path):
    """A replacement with the same integers is not the originating saved step."""
    from sqlalchemy import text
    app = create_app(database_path=tmp_path / 'reuse.db')
    with TestClient(app) as client:
        with app.state.database_engine.begin() as connection:
            connection.execute(text("""
                CREATE TRIGGER replace_origin BEFORE INSERT ON practice_challenges
                BEGIN
                    DELETE FROM learning_paths WHERE id = 1;
                    INSERT INTO learning_paths (id, goal_id) VALUES (1, 1);
                    INSERT INTO learning_path_steps (id, path_id, skill_id)
                    VALUES (NEW.step_id, 1, 75);
                END
            """))
        response = client.post('/agent/practice')
        assert 'Could not save your practice challenge' in response.text
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 0
            assert connection.scalar(text('SELECT count(*) FROM challenge_tasks')) == 0
