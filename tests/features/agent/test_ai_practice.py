import pytest
from fastapi.testclient import TestClient
from app.main import create_app

CONTENT = dict(title='Bridge React to Python', introduction='Use your component experience.',
               tasks=['Create a list.', 'Add a task.', 'Print the tasks.'],
               expected_outcome='A working task list.', estimated_minutes=20)

class FakePracticeProvider:
    def __init__(self, result=None):
        self.result = CONTENT if result is None else result
        self.contexts = []
    async def generate_practice(self, context):
        self.contexts.append(context)
        return self.result


def test_contextual_ai_practice_is_explicit_saved_and_safe(tmp_path):
    provider = FakePracticeProvider()
    db = tmp_path / 'ai.db'
    with TestClient(create_app(database_path=db, practice_provider=provider)) as client:
        client.get('/')
        client.get('/ai-learning-coach')
        assert provider.contexts == []
        response = client.post('/agent/practice', data={'return_to':'/'})
        assert 'Bridge React to Python' in response.text
        assert 'AI challenge' in response.text
        assert 'Regenerate' in response.text
        assert len(provider.contexts) == 1
        assert provider.contexts[0].model_dump() == {
            'goal':'Build a task-tracker REST API with Python/FastAPI', 'active_skill':'Python',
            'held_skills': [{'name':'JavaScript','proficiency':'Intermediate','years_experience':2},
                            {'name':'React.js','proficiency':'Basic','years_experience':0},
                            {'name':'TypeScript','proficiency':'Basic','years_experience':0}]}
    with TestClient(create_app(database_path=db)) as client:
        assert 'Bridge React to Python' in client.get('/ai-learning-coach').text


def test_invalid_provider_output_falls_back_with_saved_reason_and_retry(tmp_path):
    provider = FakePracticeProvider({'title':'unsafe partial'})
    with TestClient(create_app(database_path=tmp_path/'invalid.db', practice_provider=provider)) as client:
        response = client.post('/agent/practice', headers={'HX-Request':'true'})
        assert 'Build a Python task list' in response.text
        assert 'Local challenge' in response.text
        assert 'AI returned unusable practice' in response.text
        assert 'Retry AI' in response.text
        assert 'AI returned unusable practice' in client.get('/ai-learning-coach').text


def test_provider_failure_uses_local_without_exposing_details(tmp_path):
    from openai import OpenAIError
    class FailedProvider:
        async def generate_practice(self, context):
            raise OpenAIError('private upstream details')
    with TestClient(create_app(database_path=tmp_path/'failure.db', practice_provider=FailedProvider())) as client:
        response = client.post('/agent/practice')
        assert 'Build a Python task list' in response.text
        assert 'AI is unavailable' in response.text
        assert 'private upstream details' not in response.text


def test_deadline_returns_local_and_retry(tmp_path, monkeypatch):
    import asyncio
    monkeypatch.setattr('app.features.agent.services.practice.PROVIDER_DEADLINE_SECONDS', 0.01, raising=False)
    class SlowProvider:
        async def generate_practice(self, context):
            await asyncio.sleep(1)
            return CONTENT
    with TestClient(create_app(database_path=tmp_path/'timeout.db', practice_provider=SlowProvider())) as client:
        response = client.post('/agent/practice')
        assert 'AI took too long' in response.text
        assert 'Build a Python task list' in response.text
        assert 'Retry AI' in response.text


def test_missing_credentials_immediately_saves_local_reason(tmp_path, monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    with TestClient(create_app(database_path=tmp_path/'credentials.db')) as client:
        response = client.post('/agent/practice')
        assert 'AI credentials are unavailable' in response.text
        assert 'Build a Python task list' in response.text


@pytest.mark.parametrize("headers", [{}, {"HX-Request": "true"}])
@pytest.mark.parametrize("return_to", ["/", "/ai-learning-coach"])
@pytest.mark.parametrize("mutation", ["completion", "profile", "exclusion", "goal_switch"])
def test_context_change_during_generation_retains_origin_without_wrong_recommendation(tmp_path, headers, return_to, mutation):
    from sqlalchemy import text
    class ChangingContextProvider:
        async def generate_practice(self, context):
            import asyncio
            if mutation == 'completion':
                changed = await asyncio.to_thread(client.post, '/progress/75')
            elif mutation == 'profile':
                changed = await asyncio.to_thread(client.post, '/profile/skills/7/edit',
                    data={'proficiency': 'Advanced', 'years_experience': '3'})
            elif mutation == 'exclusion':
                for skill in (75, 221, 377, 430):
                    changed = await asyncio.to_thread(client.delete, f'/goal/skills/{skill}')
            else:
                changed = await asyncio.to_thread(client.post, '/goals', data={'goal': 'Learn Node.js'})
            assert changed.status_code == 200
            return CONTENT
    app = create_app(database_path=tmp_path/'inflight.db', practice_provider=ChangingContextProvider())
    with TestClient(app) as client:
        response = client.post('/agent/practice', headers=headers, data={'return_to': return_to})
        if mutation == 'completion':
            assert '>API</h2>' in response.text
        assert 'Bridge React to Python' not in response.text
        with app.state.database_engine.connect() as connection:
            assert connection.execute(text('SELECT skill_id FROM learning_path_steps JOIN practice_challenges ON learning_path_steps.id = practice_challenges.step_id')).scalar() == 75


def test_deleted_origin_is_discarded_after_goal_switch(tmp_path):
    import asyncio
    from sqlalchemy import text
    from tests.helpers import FakeGoalSkillSuggestionProvider
    class DeletingProvider:
        async def generate_practice(self, context):
            await asyncio.to_thread(client.post, '/goals', data={'goal':'Learn Node.js'})
            await asyncio.to_thread(client.post, '/goals/1/delete')
            return CONTENT
    app = create_app(database_path=tmp_path/'deleted.db', practice_provider=DeletingProvider(),
                     goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app) as client:
        response = client.post('/agent/practice', follow_redirects=False)
        assert response.status_code == 303
        assert response.headers['location'] == '/ai-learning-coach?practice_changed=1'
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 0


def test_delayed_feedback_and_cleanup_are_available_in_coach(tmp_path):
    with TestClient(create_app(database_path=tmp_path/'feedback.db')) as client:
        page = client.get('/ai-learning-coach').text
        assert 'Taking longer than expected' in page
        assert '10000' in page
        assert 'clearTimeout' in page
        assert 'htmx:afterRequest' in page or 'hx-on::after-request' in page
        assert 'Taking longer than expected' not in client.get('/').text


def test_regenerate_uses_latest_profile_retains_history_and_escapes_content(tmp_path):
    from sqlalchemy import text
    provider = FakePracticeProvider()
    app = create_app(database_path=tmp_path/'regenerate.db', practice_provider=provider)
    with TestClient(app) as client:
        client.post('/agent/practice')
        client.post('/progress/75')
        provider.result = {**CONTENT, 'title':'<script>alert(1)</script>'}
        response = client.post('/agent/practice', data={'return_to':'/'}, headers={'HX-Request':'true'})
        assert '&lt;script&gt;' in response.text
        assert '<script>alert(1)</script>' not in response.text
        assert provider.contexts[-1].active_skill == 'API'
        assert any(item.name == 'Python' for item in provider.contexts[-1].held_skills)
        with app.state.database_engine.connect() as connection:
            assert connection.execute(text('SELECT title FROM practice_challenges ORDER BY id')).scalars().all() == ['Bridge React to Python','<script>alert(1)</script>']


def test_invalid_content_variants_use_original_skill_local_practice(tmp_path):
    invalid = [None, {}, {**CONTENT,'title':' '}, {**CONTENT,'introduction':''},
               {**CONTENT,'tasks':['a','b']}, {**CONTENT,'tasks':['a','b',' ']},
               {**CONTENT,'expected_outcome':''}, {**CONTENT,'estimated_minutes':0},
               {**CONTENT,'estimated_minutes':True}, {**CONTENT,'estimated_minutes':'20'}]
    provider = FakePracticeProvider()
    with TestClient(create_app(database_path=tmp_path/'validation.db', practice_provider=provider)) as client:
        for output in invalid:
            provider.result = output
            response = client.post('/agent/practice', headers={'HX-Request':'true'})
            assert 'Local challenge' in response.text
            assert 'Build a Python task list' in response.text
            assert 'Retry AI' in response.text


def test_exclusion_and_goal_switch_keep_original_challenge(tmp_path):
    import asyncio
    from sqlalchemy import text
    from tests.helpers import FakeGoalSkillSuggestionProvider
    class SwitchingProvider:
        async def generate_practice(self, context):
            for skill in (75,221,377,430):
                await asyncio.to_thread(client.delete, f'/goal/skills/{skill}')
            await asyncio.to_thread(client.post, '/goals', data={'goal':'Learn Node.js'})
            return CONTENT
    app = create_app(database_path=tmp_path/'switch.db', practice_provider=SwitchingProvider(),
                     goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app) as client:
        response = client.post('/agent/practice', headers={'HX-Request':'true'})
        assert 'Bridge React to Python' not in response.text
        with app.state.database_engine.connect() as connection:
            assert connection.execute(text('SELECT goal_id, skill_id FROM learning_paths JOIN learning_path_steps ON learning_paths.id=path_id JOIN practice_challenges ON learning_path_steps.id=step_id')).one() == (1,75)
        client.post('/goals/1/activate')
        assert 'Bridge React to Python' in client.get('/ai-learning-coach').text


def test_ai_storage_failure_preserves_existing_history_without_local_fallback(tmp_path):
    from sqlalchemy import text
    provider = FakePracticeProvider()
    app = create_app(database_path=tmp_path/'storage.db', practice_provider=provider)
    with TestClient(app) as client:
        client.post('/agent/practice')
        with app.state.database_engine.begin() as connection:
            connection.execute(text("CREATE TRIGGER fail_ai_task BEFORE INSERT ON challenge_tasks BEGIN SELECT RAISE(FAIL, 'disk failure'); END"))
        provider.result = {**CONTENT, 'title':'Unsaved AI challenge'}
        for headers in ({}, {'HX-Request':'true'}):
            response = client.post('/agent/practice', headers=headers)
            assert 'Could not save your practice challenge' in response.text
            assert 'Bridge React to Python' in response.text
            assert 'Unsaved AI challenge' not in response.text
            assert 'Local challenge' not in response.text
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text('SELECT count(*) FROM practice_challenges')) == 1


def test_difficulty_grading_is_rejected_as_unusable_output(tmp_path):
    provider = FakePracticeProvider({**CONTENT, 'difficulty':'Expert'})
    with TestClient(create_app(database_path=tmp_path/'difficulty.db', practice_provider=provider)) as client:
        response = client.post('/agent/practice')
        assert 'Local challenge' in response.text


def test_unparseable_structured_response_uses_local(tmp_path):
    class MalformedProvider:
        async def generate_practice(self, context):
            raise ValueError('invalid structured response')
    with TestClient(create_app(database_path=tmp_path/'parse.db', practice_provider=MalformedProvider())) as client:
        response = client.post('/agent/practice')
        assert 'AI returned unusable practice' in response.text
        assert 'Build a Python task list' in response.text
