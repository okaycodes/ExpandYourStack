from fastapi.testclient import TestClient
from sqlalchemy import text
from app.main import create_app


def test_fresh_paths_have_effective_steps_and_survive_restart(tmp_path):
    database = tmp_path / 'paths.db'
    identities = None
    for _ in range(2):
        with TestClient(create_app(database_path=database)) as client:
            assert client.get('/learning-path').status_code == 200
            with client.app.state.database_engine.connect() as connection:
                assert connection.execute(text('SELECT goal_id FROM learning_paths')).all() == [(1,)]
                current = connection.execute(text('SELECT id, path_id, skill_id FROM learning_path_steps ORDER BY id')).all()
                assert len(current) == 9  # Eight direct requirements plus QA prerequisite.
                if identities is not None:
                    assert current == identities
                identities = current


def test_requirement_edits_reuse_excluded_steps_without_provider_calls(tmp_path):
    from tests.helpers import FakeGoalSkillSuggestionProvider, LearningPathParser
    provider = FakeGoalSkillSuggestionProvider([33])
    database = tmp_path / 'edits.db'
    app = create_app(database_path=database, goal_skill_suggestion_provider=provider)
    with TestClient(app) as client:
        assert client.post('/goals', data={'goal': 'Learn Node.js'}, follow_redirects=False).status_code == 303
        with app.state.database_engine.connect() as connection:
            original = connection.execute(text('SELECT id, path_id, skill_id FROM learning_path_steps WHERE path_id = (SELECT id FROM learning_paths WHERE goal_id = 2) ORDER BY id')).all()
        assert {row.skill_id for row in original} == {7, 33}
        assert client.delete('/goal/skills/33', headers={'HX-Request': 'true'}).status_code == 200
        assert 'No goal requirements' in client.get('/learning-path').text
        assert 'aria-label="Inspect JavaScript"' not in client.get('/skill-gap-analysis').text
        with app.state.database_engine.connect() as connection:
            assert connection.execute(text('SELECT id, path_id, skill_id FROM learning_path_steps WHERE path_id = (SELECT id FROM learning_paths WHERE goal_id = 2) ORDER BY id')).all() == original
    with TestClient(create_app(database_path=database, goal_skill_suggestion_provider=provider)) as client:
        assert client.post('/goal/skills', data={'skill_id': 33}, headers={'HX-Request': 'true'}).status_code == 200
        path = LearningPathParser()
        path.feed(client.get('/learning-path').text)
        assert path.steps == [('JavaScript', 'Completed'), ('Node.js', 'Active')]
        with client.app.state.database_engine.connect() as connection:
            assert connection.execute(text('SELECT id, path_id, skill_id FROM learning_path_steps WHERE path_id = (SELECT id FROM learning_paths WHERE goal_id = 2) ORDER BY id')).all() == original
    assert len(provider.calls) == 1


def test_upgrade_previous_schema_preserves_manual_empty_goals_and_ancestors(tmp_path):
    from alembic import command
    from alembic.config import Config
    from app.core.database import PROJECT_ROOT, create_database_engine
    from tests.helpers import SkillTableParser, LearningPathParser
    database = tmp_path / 'upgrade.db'
    engine = create_database_engine(database)
    config = Config(str(PROJECT_ROOT / 'alembic.ini'))
    with engine.begin() as connection:
        config.attributes['connection'] = connection
        command.upgrade(config, '0003_owned_goals')
        connection.execute(text('INSERT INTO learner_profiles (id) VALUES (42)'))
        connection.execute(text("INSERT INTO goals VALUES (81, 42, 'Learn Docker'), (82, 42, 'Intentionally empty')"))
        connection.execute(text('UPDATE learner_profiles SET active_goal_id = 81 WHERE id = 42'))
        connection.execute(text("INSERT INTO profile_skills VALUES (42, 7, 'Expert', 9)"))
        connection.execute(text('INSERT INTO goal_requirement_sets VALUES (81), (82)'))
        connection.execute(text('INSERT INTO goal_skills VALUES (81, 33)'))
    engine.dispose()
    identities = None
    for _ in range(2):
        with TestClient(create_app(database_path=database)) as client:
            profile = SkillTableParser()
            profile.feed(client.get('/profile').text)
            assert profile.rows == ['JavaScript Expert 9 years']
            path = LearningPathParser()
            path.feed(client.get('/learning-path').text)
            assert path.steps == [('JavaScript', 'Completed'), ('Node.js', 'Active')]
            with client.app.state.database_engine.connect() as connection:
                assert connection.execute(text('SELECT goal_id FROM learning_paths ORDER BY goal_id')).all() == [(81,), (82,)]
                current = connection.execute(text('SELECT id, path_id, skill_id FROM learning_path_steps ORDER BY id')).all()
                assert {row.skill_id for row in current} == {7, 33}
                assert connection.execute(text('SELECT goal_id, skill_id FROM goal_skills')).all() == [(81, 33)]
                assert connection.execute(text('PRAGMA foreign_key_check')).all() == []
                if identities is not None:
                    assert identities == current
                identities = current


def test_path_and_step_constraints_and_cascades(tmp_path):
    import pytest
    from sqlalchemy.exc import IntegrityError
    with TestClient(create_app(database_path=tmp_path / 'constraints.db')) as client:
        engine = client.app.state.database_engine
        for statement in (
            'INSERT INTO learning_paths (goal_id) VALUES (1)',
            'INSERT INTO learning_paths (goal_id) VALUES (999)',
            'INSERT INTO learning_path_steps (path_id, skill_id) SELECT path_id, skill_id FROM learning_path_steps LIMIT 1',
            'INSERT INTO learning_path_steps (path_id, skill_id) VALUES (999, 75)',
        ):
            with pytest.raises(IntegrityError):
                with engine.begin() as connection:
                    connection.execute(text(statement))
        with engine.begin() as connection:
            connection.execute(text("INSERT INTO goals VALUES (2, 1, 'Inactive goal')"))
            connection.execute(text('INSERT INTO learning_paths VALUES (2, 2)'))
            connection.execute(text('INSERT INTO learning_path_steps (path_id, skill_id) VALUES (2, 75)'))
            connection.execute(text('DELETE FROM goals WHERE id = 2'))
            assert connection.execute(text('SELECT id FROM learning_paths WHERE goal_id = 2')).all() == []
            assert connection.execute(text('SELECT id FROM learning_path_steps WHERE path_id = 2')).all() == []
            assert connection.execute(text('SELECT count(*) FROM profile_skills')).scalar_one() == 3
            assert connection.execute(text('SELECT count(*) FROM learning_paths')).scalar_one() == 1


def test_failed_step_insert_rolls_back_new_goal_and_requirement_edit(tmp_path):
    from sqlalchemy import event
    from sqlalchemy.exc import OperationalError
    from tests.helpers import FakeGoalSkillSuggestionProvider
    app = create_app(database_path=tmp_path / 'atomic.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app, raise_server_exceptions=False) as client:
        before = client.get('/goals').text
        def fail_steps(connection, cursor, statement, parameters, context, many):
            if statement.startswith('INSERT INTO learning_path_steps'):
                raise OperationalError(statement, parameters, RuntimeError('write failed'))
        event.listen(app.state.database_engine, 'before_cursor_execute', fail_steps)
        try:
            assert client.post('/goals', data={'goal': 'Learn Node.js'}).status_code == 503
            response = client.post('/goal/skills', data={'skill_id': 33}, headers={'HX-Request': 'true'})
            assert response.status_code >= 500
            assert 'HX-Trigger-After-Swap' not in response.headers
        finally:
            event.remove(app.state.database_engine, 'before_cursor_execute', fail_steps)
        assert client.get('/goals').text == before
        assert 'aria-label="Inspect Node.js"' not in client.get('/skill-gap-analysis').text
        with app.state.database_engine.connect() as connection:
            assert connection.execute(text('SELECT count(*) FROM goals')).scalar_one() == 1
            assert connection.execute(text('SELECT count(*) FROM learning_paths')).scalar_one() == 1


def test_shared_prerequisite_remains_visible_until_last_requirement_removed(tmp_path):
    from tests.helpers import FakeGoalSkillSuggestionProvider, LearningPathParser
    provider = FakeGoalSkillSuggestionProvider([33, 26])
    with TestClient(create_app(database_path=tmp_path / 'shared.db', goal_skill_suggestion_provider=provider)) as client:
        client.post('/goals', data={'goal': 'JavaScript tools'})
        with client.app.state.database_engine.connect() as connection:
            before = connection.execute(text('SELECT id, path_id, skill_id FROM learning_path_steps WHERE path_id = 2 ORDER BY id')).all()
        client.delete('/goal/skills/33', headers={'HX-Request': 'true'})
        path = LearningPathParser()
        path.feed(client.get('/learning-path').text)
        assert path.steps == [('JavaScript', 'Completed'), ('TypeScript', 'Completed')]
        assert '2 / 2 completed' in client.get('/learning-path').text
        assert 'aria-label="Inspect JavaScript"' in client.get('/skill-gap-analysis').text
        client.delete('/goal/skills/26', headers={'HX-Request': 'true'})
        assert 'No goal requirements' in client.get('/learning-path').text
        with client.app.state.database_engine.connect() as connection:
            assert connection.execute(text('SELECT id, path_id, skill_id FROM learning_path_steps WHERE path_id = 2 ORDER BY id')).all() == before
    assert len(provider.calls) == 1
