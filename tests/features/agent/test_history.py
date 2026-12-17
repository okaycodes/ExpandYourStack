from fastapi.testclient import TestClient
from app.main import create_app


def test_history_links_select_older_practice_without_generating(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'history.db')) as client:
        client.post('/agent/practice')
        client.post('/agent/practice')
        page = client.get('/ai-learning-coach').text
        assert 'challenge_id=2' in page
        assert page.index('challenge_id=2') < page.index('challenge_id=1')
        assert 'skill_id=75' in client.get('/learning-path').text
        for headers in ({}, {'HX-Request': 'true', 'HX-Target': 'workspace'}):
            page = client.get('/ai-learning-coach?goal_id=1&skill_id=75&challenge_id=1', headers=headers).text
            assert 'data-challenge-id="1"' in page
            assert 'Build a Python task list' in page


def test_history_survives_completed_excluded_reintroduced_steps_and_restart(tmp_path):
    db = tmp_path / 'retained.db'
    with TestClient(create_app(database_path=db)) as client:
        client.post('/agent/practice')
        client.post('/progress/75')
        page = client.get('/ai-learning-coach?skill_id=75').text
        assert 'Completed' in page and 'data-challenge-id="1"' in page
        assert 'data-challenge-id=' not in client.get('/ai-learning-coach').text
        client.post('/agent/practice')
        assert 'Define a task service contract' in client.get('/ai-learning-coach').text
        for skill in (75, 221, 377, 430, 92, 277, 414, 13):
            client.delete(f'/goal/skills/{skill}')
        page = client.get('/ai-learning-coach?skill_id=75&challenge_id=1').text
        assert 'Excluded' in page
        assert 'Build a Python task list' in page
        client.post('/goal/skills', data={'skill_id': 75})
        assert 'Completed' in client.get('/ai-learning-coach?skill_id=75&challenge_id=1').text
    with TestClient(create_app(database_path=db)) as client:
        page = client.get('/ai-learning-coach?skill_id=75&challenge_id=1').text
        assert 'data-challenge-id="1"' in page
        assert 'Build a Python task list' in page


def test_history_goal_context_and_recoverable_invalid_references(tmp_path):
    from tests.helpers import FakeGoalSkillSuggestionProvider
    with TestClient(create_app(database_path=tmp_path / 'goals.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))) as client:
        client.post('/agent/practice')
        client.post('/goals', data={'goal': 'Learn Python for scripts'})
        client.post('/agent/practice')
        page = client.get('/ai-learning-coach').text
        assert 'challenge_id=2' in page and 'challenge_id=1' not in page
        page = client.get('/ai-learning-coach?goal_id=1&challenge_id=1').text
        assert 'data-challenge-id="1"' in page
        assert 'Build a task-tracker' in page
        assert 'Learn Python for scripts' in client.get('/').text
        for query in ('challenge_id=999', 'challenge_id=abc', 'goal_id=999', 'skill_id=-1', 'goal_id=2&challenge_id=1'):
            for headers in ({}, {'HX-Request': 'true'}):
                page = client.get('/ai-learning-coach?' + query, headers=headers).text
                assert 'This saved practice is unavailable' in page
                assert 'data-challenge-id=' not in page
        assert 'data-challenge-id="2"' in client.get('/ai-learning-coach').text
        client.post('/goals/1/delete')
        assert 'This saved practice is unavailable' in client.get('/ai-learning-coach?goal_id=1&challenge_id=1').text
        assert 'data-challenge-id="2"' in client.get('/ai-learning-coach').text


def test_step_link_preserves_origin_after_goal_switch(tmp_path):
    from html import unescape
    import re
    from tests.helpers import FakeGoalSkillSuggestionProvider
    with TestClient(create_app(database_path=tmp_path / 'links.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))) as client:
        client.post('/agent/practice')
        page = client.get('/learning-path').text
        link = unescape(re.search(r'href="([^"]*skill_id=75[^"]*)"', page).group(1))
        client.post('/goals', data={'goal': 'Python scripts'})
        page = client.get(link).text
        assert 'data-challenge-id="1"' in page
        assert 'Python scripts' in client.get('/').text


def test_extreme_history_references_are_recoverable(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'limits.db')) as client:
        for key in ('goal_id', 'skill_id', 'challenge_id'):
            for value in ('9223372036854775808', '0', '-1', '9' * 4301):
                page = client.get('/ai-learning-coach', params={key: value})
                assert page.status_code == 200
                assert 'This saved practice is unavailable' in page.text


def test_equal_time_history_preserves_ai_text_and_generation_targets_active_step(tmp_path, monkeypatch):
    from datetime import datetime, timezone
    from app.features.agent import models

    class FrozenTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 12, 16, tzinfo=timezone.utc)

    class Provider:
        def __init__(self):
            self.skills = []

        async def generate_practice(self, context):
            self.skills.append(context.active_skill)
            return dict(title=f'Exercise {len(self.skills)}', introduction='Saved introduction',
                        tasks=['First instruction', 'Second instruction', 'Third instruction'],
                        expected_outcome='Saved outcome', estimated_minutes=17)

    monkeypatch.setattr(models, 'datetime', FrozenTime)
    provider = Provider()
    db = tmp_path / 'ai.db'
    with TestClient(create_app(database_path=db, practice_provider=provider)) as client:
        client.post('/agent/practice')
        client.post('/agent/practice')
        page = client.get('/ai-learning-coach').text
        assert page.index('challenge_id=2') < page.index('challenge_id=1')
        client.post('/progress/75')
        page = client.get('/ai-learning-coach?challenge_id=1').text
        assert 'Exercise 1' in page and '17 minutes' in page and 'AI challenge' in page
        assert page.index('First instruction') < page.index('Second instruction') < page.index('Third instruction')
        client.post('/agent/practice?challenge_id=1&skill_id=75')
        assert provider.skills == ['Python', 'Python', 'API']
        client.get('/ai-learning-coach?challenge_id=1', headers={'HX-Request': 'true'})
        assert len(provider.skills) == 3
    with TestClient(create_app(database_path=db, practice_provider=provider)) as client:
        page = client.get('/ai-learning-coach?challenge_id=1').text
        assert 'Saved introduction' in page and 'Saved outcome' in page
        assert len(provider.skills) == 3


def test_history_read_failure_is_recoverable_and_preserves_saved_exercises(tmp_path):
    from sqlalchemy import event
    from sqlalchemy.exc import OperationalError
    app = create_app(database_path=tmp_path / 'read.db')
    with TestClient(app) as client:
        client.post('/agent/practice')

        def fail_history(connection, cursor, statement, parameters, context, executemany):
            if statement.startswith('SELECT practice_challenges'):
                raise OperationalError(statement, parameters, OSError('storage unavailable'))

        event.listen(app.state.database_engine, 'before_cursor_execute', fail_history)
        try:
            for headers in ({}, {'HX-Request': 'true'}):
                page = client.get('/ai-learning-coach', headers=headers)
                assert page.status_code == 200
                assert 'Could not load practice history' in page.text
                assert 'data-challenge-id=' not in page.text
        finally:
            event.remove(app.state.database_engine, 'before_cursor_execute', fail_history)
        assert 'data-challenge-id="1"' in client.get('/ai-learning-coach?challenge_id=1').text


def test_history_table_is_in_a_closed_accordion_with_return_only_on_selected_history(tmp_path):
    import re
    from tests.features.agent.test_ai_practice import FakePracticeProvider
    provider = FakePracticeProvider()
    with TestClient(create_app(database_path=tmp_path / 'accordion.db', practice_provider=provider)) as client:
        client.post('/agent/practice')
        client.post('/agent/practice')
        page = client.get('/ai-learning-coach').text
        accordion = re.search(r'<details\b([^>]*)>\s*<summary>Practice history \(2\)</summary>', page)
        assert accordion is not None
        assert not re.search(r'\bopen\b', accordion.group(1))
        for column in ('Challenge', 'Skill', 'Step status', 'Source', 'Created (UTC)', 'Action'):
            assert f'<th scope="col">{column}</th>' in page
        assert '>View</a>' in page
        assert 'Return to current practice' not in page
        for headers in ({}, {'HX-Request': 'true', 'HX-Target': 'workspace'}):
            selected = client.get('/ai-learning-coach?challenge_id=1', headers=headers)
            assert selected.status_code == 200
            assert 'Return to current practice' in selected.text
            assert 'aria-current="true"' in selected.text
            assert 'data-challenge-id="1"' in selected.text
        assert len(provider.contexts) == 2
