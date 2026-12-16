"""Post-implementation checks for explicit skill completion from Coach."""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from threading import Event

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event, text
from sqlalchemy.exc import OperationalError

from app.main import create_app
from tests.features.agent.test_ai_practice import CONTENT, FakePracticeProvider
from tests.features.agent.test_task_completion import save, tasks
from tests.helpers import FakeGoalSkillSuggestionProvider, SkillTableParser


class CompletionForm(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.action: str | None = None
        self.data = {}
        self.inside = False
        self.feed(page)

    @property
    def url(self) -> str:
        assert self.action is not None, 'Expected a skill completion form'
        return self.action

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'form':
            action = attrs.get('action') or ''
            self.inside = action.startswith('/agent/challenges/')
            if self.inside:
                self.action = action
        elif self.inside and tag == 'input':
            self.data[attrs['name']] = attrs.get('value', '')

    def handle_endtag(self, tag):
        if tag == 'form':
            self.inside = False


def ready_challenge(client):
    response = client.post('/agent/practice')
    for task in tasks(response):
        response = save(client, task)
    form = CompletionForm(response.text)
    assert form.action is not None
    return form


def held_rows(client):
    parser = SkillTableParser()
    parser.feed(client.get('/profile').text)
    return parser.rows


@pytest.mark.parametrize('headers', [{}, {'HX-Request': 'true', 'HX-Target': 'workspace'}])
def test_explicit_completion_stays_in_coach_updates_progress_and_does_not_generate(tmp_path, headers):
    provider = FakePracticeProvider()
    with TestClient(create_app(database_path=tmp_path / 'complete.db', practice_provider=provider)) as client:
        form = ready_challenge(client)
        assert '>Python</h2>' in client.get('/ai-learning-coach').text
        assert not any(row.startswith('Python ') for row in held_rows(client))
        response = client.post(form.url, data=form.data, headers=headers)
        assert response.status_code == 200
        assert 'Python marked complete.' in response.text
        assert '>API</h2>' in response.text
        assert '1 of 9 completed' in response.text
        assert 'Create a practice challenge</button>' in response.text
        assert 'Saved practice challenge' not in response.text
        assert any('Python Basic 0' in row for row in held_rows(client))
        if headers:
            assert '<main id="workspace">' in response.text
            assert 'progressChanged' in response.headers['HX-Trigger-After-Swap']
            assert response.headers['HX-Push-Url'].startswith('/ai-learning-coach?completed_skill=')
        else:
            assert response.url.path == '/ai-learning-coach'
        assert len(provider.contexts) == 1
        repeated = client.post(form.url, data=form.data, headers=headers)
        assert 'not ready' in repeated.text
        assert 'Python marked complete.' not in repeated.text
        assert not any(row.startswith('API ') for row in held_rows(client))
        historical = client.get('/ai-learning-coach?challenge_id=1')
        assert all(task['checked'] for task in tasks(historical))
        assert CompletionForm(historical.text).action is None
        save(client, tasks(historical)[0], False)
        assert any('Python Basic 0' in row for row in held_rows(client))


def test_unchecked_or_unsaved_tasks_cannot_complete_and_old_checked_challenge_can(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'older.db')) as client:
        response = client.post('/agent/practice')
        assert CompletionForm(response.text).action is None
        submitted = tasks(response)[0]['data']
        forged = client.post('/agent/challenges/1/complete', data={**submitted, 'done': 'true'})
        assert 'not ready' in forged.text
        assert not any(row.startswith('Python ') for row in held_rows(client))
        for task in tasks(response):
            save(client, task)
        newer = client.post('/agent/practice')
        assert CompletionForm(newer.text).action is None
        older = client.get('/ai-learning-coach?challenge_id=1')
        form = CompletionForm(older.text)
        assert form.action is not None
        assert '>API</h2>' in client.post(form.url, data=form.data).text


def test_next_step_saved_exercise_and_all_complete_guidance_without_provider_calls(tmp_path):
    provider = FakePracticeProvider()
    app = create_app(database_path=tmp_path / 'next.db', practice_provider=provider,
                     goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))
    with TestClient(app) as client:
        form = ready_challenge(client)
        client.post('/progress/75')
        provider.result = {**CONTENT, 'title': 'Practice the API contract'}
        client.post('/agent/practice')
        client.delete('/profile/skills/75')
        response = client.post(form.url, data=form.data)
        assert '>API</h2>' in response.text
        assert 'Practice the API contract' in response.text
        assert len(provider.contexts) == 2
        client.delete('/profile/skills/75')
        client.post('/goals', data={'goal': 'Practice Python alone'})
        form = ready_challenge(client)
        response = client.post(form.url, data=form.data, headers={'HX-Request': 'true'})
        assert 'All requirements complete' in response.text
        assert '1 of 1 completed' in response.text
        assert CompletionForm(response.text).action is None
        assert len(provider.contexts) == 3


@pytest.mark.parametrize('mutation', ['uncheck', 'goal_switch', 'complete_elsewhere', 'exclude', 'delete', 'token', 'unowned', 'invalid'])
def test_stale_or_ineligible_coach_completion_cannot_complete_an_unrelated_skill(tmp_path, mutation):
    app = create_app(database_path=tmp_path / 'stale.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))
    with TestClient(app) as client:
        form = ready_challenge(client)
        if mutation == 'uncheck':
            save(client, tasks(client.get('/ai-learning-coach'))[0], False)
        elif mutation in ('goal_switch', 'delete'):
            client.post('/goals', data={'goal': 'A different Python goal'})
            if mutation == 'delete':
                client.post('/goals/1/delete')
        elif mutation == 'complete_elsewhere':
            client.post('/progress/75')
            client.post('/profile/skills/75/edit', data={'proficiency': 'Advanced', 'years_experience': '3'})
        elif mutation == 'exclude':
            client.delete('/goal/skills/430')
            client.delete('/goal/skills/75')
        elif mutation == 'token':
            form.data['step_incarnation'] = '0' * 32
        elif mutation == 'unowned':
            with app.state.database_engine.begin() as connection:
                connection.execute(text('INSERT INTO learner_profiles (id, active_goal_id) VALUES (2, NULL)'))
                connection.execute(text("INSERT INTO goals (id, learner_profile_id, description) VALUES (99, 2, 'Foreign goal')"))
            form.data['goal_id'] = '99'
        else:
            form.action = '/agent/challenges/' + str(2**63) + '/complete'
        before = held_rows(client)
        response = client.post(form.url, data=form.data, headers={'HX-Request': 'true'})
        assert 'not ready' in response.text or 'unavailable' in response.text
        assert 'marked complete.' not in response.text
        assert held_rows(client) == before


@pytest.mark.parametrize('headers', [{}, {'HX-Request': 'true'}])
@pytest.mark.parametrize('failure', ['insert', 'commit'])
def test_completion_storage_failure_preserves_progress_and_allows_retry(tmp_path, headers, failure):
    app = create_app(database_path=tmp_path / 'failure.db')
    with TestClient(app) as client:
        form = ready_challenge(client)
        def fail_commit(connection):
            raise OperationalError('COMMIT', {}, RuntimeError('private storage failure'))
        if failure == 'insert':
            with app.state.database_engine.begin() as connection:
                connection.execute(text("CREATE TRIGGER fail_completion BEFORE INSERT ON profile_skills WHEN NEW.skill_id = 75 BEGIN SELECT RAISE(FAIL, 'private storage failure'); END"))
        else:
            event.listen(app.state.database_engine, 'commit', fail_commit)
        try:
            response = client.post(form.url, data=form.data, headers=headers)
            assert 'Could not mark the skill complete' in response.text
            assert 'private storage failure' not in response.text
            assert 'marked complete.' not in response.text
            assert '>Python</h2>' in response.text
            assert all(task['checked'] for task in tasks(response))
            assert not any(row.startswith('Python ') for row in held_rows(client))
        finally:
            if failure == 'insert':
                with app.state.database_engine.begin() as connection:
                    connection.execute(text('DROP TRIGGER fail_completion'))
            else:
                event.remove(app.state.database_engine, 'commit', fail_commit)
        assert 'Python marked complete.' in client.post(form.url, data=form.data).text


@pytest.mark.parametrize('mutation', ['task', 'goal', 'step'])
def test_completion_revalidates_after_a_concurrent_write_finishes(tmp_path, mutation):
    app = create_app(database_path=tmp_path / 'concurrent.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))
    with TestClient(app) as client:
        form = ready_challenge(client)
        client.post('/goals', data={'goal': 'Second Python goal'})
        client.post('/goals/1/activate')
        started = Event()
        def observe_begin(connection, cursor, statement, parameters, context, executemany):
            if statement == 'BEGIN IMMEDIATE':
                started.set()
        engine = app.state.database_engine
        with engine.connect() as pending:
            pending.exec_driver_sql('BEGIN IMMEDIATE')
            if mutation == 'task':
                pending.exec_driver_sql('UPDATE challenge_tasks SET done = 0 WHERE id = 1')
            elif mutation == 'goal':
                pending.exec_driver_sql('UPDATE learner_profiles SET active_goal_id = 2 WHERE id = 1')
            else:
                pending.exec_driver_sql("INSERT INTO profile_skills (profile_id,skill_id,proficiency_level,years_experience) VALUES (1,75,'Advanced',3)")
            event.listen(engine, 'before_cursor_execute', observe_begin)
            try:
                with ThreadPoolExecutor(max_workers=1) as pool:
                    request = pool.submit(client.post, form.url, data=form.data)
                    try:
                        assert started.wait(3)
                    finally:
                        pending.commit()
                    response = request.result(timeout=5)
                assert 'not ready' in response.text
                rows = held_rows(client)
                assert not any(row.startswith('API ') for row in rows)
                if mutation == 'step':
                    assert any('Python Advanced 3' in row for row in rows)
                else:
                    assert not any(row.startswith('Python ') for row in rows)
            finally:
                event.remove(engine, 'before_cursor_execute', observe_begin)


def test_path_and_graph_completion_remain_available_without_task_checks(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'path.db')) as client:
        response = client.post('/agent/practice')
        assert not any(task['checked'] for task in tasks(response))
        assert client.post('/progress/13', data={'full_path': 'true'}).status_code == 200
        assert client.post('/progress/75', data={'expanded': 'true'}).status_code == 200
        assert any('Python Basic 0' in row for row in held_rows(client))
        assert any('Docker Basic 0' in row for row in held_rows(client))
        assert not any(task['checked'] for task in tasks(client.get('/ai-learning-coach?challenge_id=1')))
