import re

from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import FakeGoalSkillSuggestionProvider
from tests.features.agent.test_coach import preview, recommendation
from tests.features.learning_paths.test_learning_paths import path_steps


def activation_urls(client):
    return re.findall(r'action="(/goals/\d+/activate)"', client.get('/goals').text)


def test_saved_goal_activation_reuses_manual_requirements_without_provider(tmp_path):
    provider = FakeGoalSkillSuggestionProvider([75])
    path = tmp_path / 'switch.db'
    with TestClient(create_app(database_path=path, goal_skill_suggestion_provider=provider)) as client:
        client.post('/goal/skills', data={'skill_id': 33})
        client.post('/goals', data={'goal': 'Learn Python'})
        urls = activation_urls(client)
        assert len(urls) == 1
        response = client.post(urls[0], headers={'HX-Request': 'true'})
        assert response.status_code == 200
        assert 'Goal activated.' in response.text
        assert 'profileChanged' in response.headers['HX-Trigger-After-Swap']
        assert 'Node.js' in client.get('/goal/requirements').text
        assert 'FastAPI' in client.get('/learning-path').text
        assert len(provider.calls) == 1
    with TestClient(create_app(database_path=path, goal_skill_suggestion_provider=provider)) as client:
        assert 'Node.js' in client.get('/goal/requirements').text
        assert 'FastAPI' in client.get('/').text
        assert len(provider.calls) == 1


def test_invalid_goal_reference_has_recoverable_feedback_on_goals(tmp_path):
    with TestClient(create_app(database_path=tmp_path / 'invalid.db')) as client:
        response = client.post('/goals/not-a-goal/activate')
        assert response.status_code == 422
        assert 'This saved goal is unavailable' in response.text
        assert '<h1>Goals</h1>' in response.text
        assert 'data-retry="false"' in response.text
        assert 'FastAPI' in client.get('/').text


def test_switching_counts_global_skills_and_preserves_empty_goals(tmp_path):
    from tests.helpers import LearningPathParser
    provider = FakeGoalSkillSuggestionProvider([])
    with TestClient(create_app(database_path=tmp_path / 'progress.db', goal_skill_suggestion_provider=provider)) as client:
        client.post('/goals', data={'goal': 'Thoughtful collaboration'})
        demo_url = activation_urls(client)[0]
        client.post('/goal/skills', data={'skill_id': 13})
        client.post('/progress/13')
        client.post(demo_url)
        parser = LearningPathParser()
        parser.feed(client.get('/learning-path').text)
        assert dict(parser.steps)['Docker'] == 'Completed'
        assert dict(parser.steps)['Python'] == 'Active'
        dashboard = client.get('/')
        assert '1 of 9 skills (11%)' in dashboard.text
        assert path_steps(dashboard) == [
            ('Python', 'Active'), ('API', 'Pending'), ('REST API', 'Pending'),
            ('FastAPI', 'Pending'), ('SQL', 'Pending'),
        ]
        assert sorted(re.findall(r'aria-label="Inspect ([^"]+)"', dashboard.text)) == [
            'API', 'Automation Testing', 'Docker', 'FastAPI', 'Python',
            'QA', 'REST API', 'SQL', 'SQLite',
        ]
        for response in (dashboard, preview(client), client.get('/ai-learning-coach')):
            assert recommendation(response) == 'Python'
        other_url = activation_urls(client)[0]
        client.post(other_url)
        dashboard = client.get('/')
        assert 'Thoughtful collaboration' in dashboard.text
        assert '1 of 1 skill (100%)' in dashboard.text
        assert path_steps(dashboard) == [('Docker', 'Completed')]
        assert path_steps(client.get('/learning-path')) == [('Docker', 'Completed')]
        assert re.findall(r'aria-label="Inspect ([^"]+)"', dashboard.text) == ['Docker']
        for response in (dashboard, preview(client), client.get('/ai-learning-coach')):
            assert recommendation(response) == 'All requirements complete'
        client.post(demo_url)
        client.delete('/profile/skills/13')
        client.post(other_url)
        parser = LearningPathParser()
        parser.feed(client.get('/learning-path').text)
        assert parser.steps == [('Docker', 'Active')]
        dashboard = client.get('/')
        assert '0 of 1 skill (0%)' in dashboard.text
        assert path_steps(dashboard) == [('Docker', 'Active')]
        assert re.findall(r'aria-label="Inspect ([^"]+)"', dashboard.text) == ['Docker']
        for response in (dashboard, preview(client), client.get('/ai-learning-coach')):
            assert recommendation(response) == 'Docker'
        client.delete('/goal/skills/13')
        client.post(demo_url)
        client.post(other_url)
        assert 'No goal requirements' in client.get('/learning-path').text
        assert 'Search skills' in client.get('/ai-learning-coach').text
        assert len(provider.calls) == 1


def test_failed_activation_rolls_back_and_keeps_retry_on_goals(tmp_path):
    from sqlalchemy import event
    from sqlalchemy.exc import OperationalError
    app = create_app(database_path=tmp_path / 'rollback.db', goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))
    with TestClient(app, raise_server_exceptions=False) as client:
        client.post('/goals', data={'goal': 'Learn Python'})
        url = activation_urls(client)[0]
        def fail(connection, cursor, statement, parameters, context, many):
            if statement.startswith('UPDATE learner_profiles'):
                raise OperationalError(statement, parameters, RuntimeError('write failed'))
        event.listen(app.state.database_engine, 'before_cursor_execute', fail)
        try:
            for headers in ({}, {'HX-Request': 'true'}):
                response = client.post(url, headers=headers)
                assert response.status_code == 503
                assert 'Could not activate your goal' in response.text
                assert 'HX-Trigger-After-Swap' not in response.headers
                assert 'Learn Python' in client.get('/').text
        finally:
            event.remove(app.state.database_engine, 'before_cursor_execute', fail)
        assert client.post(url).status_code == 200


def test_unknown_foreign_and_current_goal_activation(tmp_path):
    from sqlalchemy import text
    provider = FakeGoalSkillSuggestionProvider([75])
    app = create_app(database_path=tmp_path / 'ownership.db', goal_skill_suggestion_provider=provider)
    with TestClient(app) as client:
        client.post('/goals', data={'goal': 'Learn Python'})
        demo_url = activation_urls(client)[0]
        with app.state.database_engine.begin() as connection:
            connection.execute(text('INSERT INTO learner_profiles (id, active_goal_id) VALUES (99, NULL)'))
            connection.execute(text("INSERT INTO goals (id, learner_profile_id, description) VALUES (999, 99, 'Foreign goal')"))
        for reference in ('999', '99999999', '-1', '0', '9223372036854775808', '9' * 100, '9' * 4301):
            for headers in ({}, {'HX-Request': 'true'}):
                response = client.post(f'/goals/{reference}/activate', headers=headers)
                assert response.status_code == 422
                assert 'unavailable' in response.text
                assert 'Learn Python' in client.get('/').text
        response = client.post(demo_url, follow_redirects=False)
        assert response.status_code == 303
        assert response.headers['location'] == '/goals?notice=activated'
        assert client.post(demo_url).status_code == 200
        assert 'FastAPI' in client.get('/').text
        assert len(provider.calls) == 1
