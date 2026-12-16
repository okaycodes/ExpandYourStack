"""Verify saved task checks after implementation, through HTTP and schema seams."""
from html.parser import HTMLParser

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, text

from app.main import create_app
from tests.features.agent.test_ai_practice import FakePracticeProvider
from tests.helpers import FakeGoalSkillSuggestionProvider


class TaskForms(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.forms = []
        self.current = None
        self.feed(page)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'form' and attrs.get('action', '').startswith('/agent/tasks/'):
            self.current = {'action': attrs['action'], 'data': {}, 'checked': False}
        elif self.current is not None and tag == 'input':
            if attrs.get('type') == 'checkbox':
                self.current['checked'] = 'checked' in attrs
            elif attrs.get('name'):
                self.current['data'][attrs['name']] = attrs.get('value', '')

    def handle_endtag(self, tag):
        if tag == 'form' and self.current is not None:
            self.forms.append(self.current)
            self.current = None


def tasks(response):
    assert response.status_code == 200
    return TaskForms(response.text).forms


def save(client, form, checked=True, headers=None):
    data = {**form['data']}
    if checked:
        data['done'] = 'true'
    return client.post(form['action'], data=data, headers=headers or {})


@pytest.mark.parametrize('headers', [{}, {'HX-Request': 'true'}])
@pytest.mark.parametrize('use_ai', [False, True])
def test_check_uncheck_retains_state_and_content_without_provider_or_progress_changes(tmp_path, monkeypatch, headers, use_ai):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    provider = FakePracticeProvider() if use_ai else None
    database = tmp_path / 'checks.db'
    app = create_app(database_path=database, practice_provider=provider)
    with TestClient(app) as client:
        generated = client.post('/agent/practice')
        original = tasks(generated)
        assert len(original) == 3 and not any(form['checked'] for form in original)
        profile = client.get('/profile').text
        checked = save(client, original[0], headers=headers)
        assert [form['checked'] for form in tasks(checked)] == [True, False, False]
        assert checked.url.path == ('/agent/tasks/1' if headers else '/ai-learning-coach')
        assert tasks(client.get('/ai-learning-coach'))[0]['checked']
        assert client.get('/profile').text == profile
        assert not tasks(client.get('/'))
        if provider:
            assert len(provider.contexts) == 1
    with TestClient(create_app(database_path=database)) as client:
        restored = tasks(client.get('/ai-learning-coach'))
        assert restored[0]['checked']
        assert [form['checked'] for form in tasks(save(client, restored[0], False, headers))] == [False] * 3


def test_regeneration_and_historical_completed_excluded_tasks_are_independent(tmp_path):
    app = create_app(database_path=tmp_path / 'history.db')
    with TestClient(app) as client:
        first = tasks(client.post('/agent/practice'))
        save(client, first[0])
        second = tasks(client.post('/agent/practice'))
        assert not any(form['checked'] for form in second)
        selection = '/ai-learning-coach?goal_id=1&skill_id=75&challenge_id=1'
        assert tasks(client.get(selection))[0]['checked']
        client.post('/progress/75')
        completed = client.get(selection)
        assert 'Completed' in completed.text
        assert tasks(save(client, tasks(completed)[1]))[1]['checked']
        for skill in (75, 221, 377, 430, 92, 277, 414, 13):
            client.delete(f'/goal/skills/{skill}')
        excluded = client.get(selection)
        assert 'Excluded' in excluded.text
        assert not tasks(save(client, tasks(excluded)[0], False))[0]['checked']
        client.post('/goal/skills', data={'skill_id': 75})
        assert tasks(client.get(selection))[1]['checked']
        client.delete('/profile/skills/75')
        assert tasks(client.get(selection))[1]['checked']
        assert '>Python</h2>' in client.get('/ai-learning-coach').text


def test_all_checked_tasks_do_not_complete_a_skill(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'independent.db')) as client:
        for form in tasks(client.post('/agent/practice')):
            save(client, form)
        page = client.get('/ai-learning-coach')
        assert all(form['checked'] for form in tasks(page))
        assert '>Python</h2>' in page.text


@pytest.mark.parametrize('headers', [{}, {'HX-Request': 'true'}])
def test_task_save_failure_preserves_previous_state_and_supports_retry(tmp_path, headers):
    app = create_app(database_path=tmp_path / 'failure.db')
    with TestClient(app) as client:
        form = tasks(client.post('/agent/practice'))[0]
        with app.state.database_engine.begin() as connection:
            connection.execute(text("CREATE TRIGGER fail_check BEFORE UPDATE OF done ON challenge_tasks BEGIN SELECT RAISE(FAIL, 'private disk failure'); END"))
        response = save(client, form, headers=headers)
        assert 'Could not save your task check' in response.text
        assert 'private disk failure' not in response.text
        assert not tasks(response)[0]['checked']
        with app.state.database_engine.begin() as connection:
            connection.execute(text('DROP TRIGGER fail_check'))
        assert tasks(save(client, form, headers=headers))[0]['checked']


def test_commit_failure_rolls_back_task_check(tmp_path):
    from sqlalchemy.exc import OperationalError
    app = create_app(database_path=tmp_path / 'commit.db')
    with TestClient(app) as client:
        form = tasks(client.post('/agent/practice'))[0]
        def fail_commit(connection):
            raise OperationalError('COMMIT', {}, RuntimeError('simulated disk error'))
        event.listen(app.state.database_engine, 'commit', fail_commit)
        try:
            response = save(client, form, headers={'HX-Request': 'true'})
            assert 'Could not save your task check' in response.text
            assert not tasks(response)[0]['checked']
        finally:
            event.remove(app.state.database_engine, 'commit', fail_commit)
        assert tasks(save(client, form))[0]['checked']


def test_invalid_foreign_goal_and_deleted_or_reused_references_do_not_change_tasks(tmp_path):
    app = create_app(database_path=tmp_path / 'ownership.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))
    with TestClient(app) as client:
        old = tasks(client.post('/agent/practice'))[0]
        with app.state.database_engine.begin() as connection:
            connection.execute(text('INSERT INTO learner_profiles (id, active_goal_id) VALUES (2, NULL)'))
            connection.execute(text("INSERT INTO goals (id, learner_profile_id, description) VALUES (99, 2, 'Other learner goal')"))
        for field, value in [('challenge_id', '999'), ('goal_id', '999'), ('goal_id', '99'), ('skill_id', '221'),
                             ('step_incarnation', 'a' * 32), ('goal_id', str(2**63)), ('challenge_id', 'x')]:
            forged = {**old, 'data': {**old['data'], field: value}}
            assert 'unavailable' in save(client, forged).text
            assert not tasks(client.get('/ai-learning-coach'))[0]['checked']
        client.post('/goals', data={'goal': 'Practice Python in a different project'})
        current = tasks(client.post('/agent/practice'))[0]
        assert tasks(save(client, old))[0]['checked']
        assert '>Python</h2>' in client.get('/ai-learning-coach').text
        assert not tasks(client.get('/ai-learning-coach'))[0]['checked']
        mixed = {**current, 'data': {**current['data'], 'challenge_id': old['data']['challenge_id']}}
        assert 'unavailable' in save(client, mixed).text
        client.post('/goals/1/delete')
        assert 'unavailable' in save(client, old).text
        assert not tasks(client.get('/ai-learning-coach'))[0]['checked']
        # Simulate a stale form whose integers now point to the new parent records.
        stale = {**current, 'data': {**current['data'], 'step_incarnation': old['data']['step_incarnation']}}
        assert 'unavailable' in save(client, stale).text
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM challenge_tasks WHERE done = 1')) == 0


def test_reused_task_and_parent_ids_reject_original_checkbox_form(tmp_path):
    app = create_app(database_path=tmp_path / 'reused.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))
    with TestClient(app) as client:
        original = tasks(client.post('/agent/practice'))[0]
        with app.state.database_engine.connect() as connection:
            original_step_id = connection.scalar(text('SELECT step_id FROM practice_challenges WHERE id = 1'))
        client.post('/goals', data={'goal': 'Another Python goal'})
        client.post('/goals/1/delete')
        with app.state.database_engine.begin() as connection:
            connection.execute(text("INSERT INTO goals (id, learner_profile_id, description) VALUES (1, 1, 'Replacement Python goal')"))
            connection.execute(text('INSERT INTO goal_requirement_sets (goal_id) VALUES (1)'))
            connection.execute(text('DELETE FROM goal_skills WHERE goal_id = 1'))
            connection.execute(text('INSERT INTO goal_skills (goal_id, skill_id) VALUES (1, 75)'))
            connection.execute(text('INSERT INTO learning_paths (id, goal_id) VALUES (1, 1)'))
            connection.execute(text('INSERT INTO learning_path_steps (id, path_id, skill_id) VALUES (:step, 1, 75)'), {'step': original_step_id})
            incarnation = connection.scalar(text('SELECT incarnation FROM learning_path_steps WHERE id = :step'), {'step': original_step_id})
            connection.execute(text("INSERT INTO practice_challenges (id,step_id,step_incarnation,title,introduction,expected_outcome,estimated_minutes,source,created_at) VALUES (1,:step,:incarnation,'Replacement','New introduction','New outcome',10,'Local challenge',CURRENT_TIMESTAMP)"), {'step': original_step_id, 'incarnation': incarnation})
            for position in (1, 2, 3):
                connection.execute(text('INSERT INTO challenge_tasks (id,challenge_id,position,instruction) VALUES (:position,1,:position,:instruction)'), {'position': position, 'instruction': f'New instruction {position}'})
        response = save(client, original, headers={'HX-Request': 'true'})
        assert 'unavailable' in response.text
        assert not any(form['checked'] for form in tasks(response))
        assert '>Python</h2>' in client.get('/ai-learning-coach').text


def test_task_migration_backfills_unchecked_without_changing_existing_rows(tmp_path):
    from alembic import command
    from alembic.config import Config
    from app.core.database import PROJECT_ROOT
    from app.core.migrations import upgrade_database
    app = create_app(database_path=tmp_path / 'migration.db')
    with TestClient(app) as client:
        client.post('/agent/practice')
        engine = app.state.database_engine
        config = Config(str(PROJECT_ROOT / 'alembic.ini'))
        with engine.begin() as connection:
            config.attributes['connection'] = connection
            command.downgrade(config, '0007_repair_step_incarnations')
        tables = ('goals', 'learner_profiles', 'profile_skills', 'goal_skills',
                  'learning_paths', 'learning_path_steps', 'practice_challenges', 'challenge_tasks')
        with engine.connect() as connection:
            columns = {table: ','.join(row[1] for row in connection.exec_driver_sql(f'PRAGMA table_info({table})')) for table in tables}
            before = {table: connection.exec_driver_sql(f'SELECT {columns[table]} FROM {table} ORDER BY 1').all() for table in tables}
        upgrade_database(engine)
        with engine.connect() as connection:
            assert {table: connection.exec_driver_sql(f'SELECT {columns[table]} FROM {table} ORDER BY 1').all() for table in tables} == before
            assert connection.exec_driver_sql('SELECT done FROM challenge_tasks').scalars().all() == [0, 0, 0]
            assert not connection.exec_driver_sql('PRAGMA foreign_key_check').all()
        assert len(tasks(client.get('/ai-learning-coach'))) == 3
