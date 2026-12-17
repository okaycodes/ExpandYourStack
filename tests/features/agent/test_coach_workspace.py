"""Post-implementation checks for the dedicated Coach workspace."""
import re

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.features.agent.test_ai_practice import CONTENT, FakePracticeProvider


def test_dashboard_and_refreshed_preview_stay_compact_after_generation(tmp_path):
    provider = FakePracticeProvider()
    with TestClient(create_app(database_path=tmp_path / 'preview.db', practice_provider=provider)) as client:
        client.post('/agent/practice')
        for url, headers in (
            ('/', {}),
            ('/', {'HX-Request': 'true', 'HX-Target': 'workspace'}),
            ('/ai-learning-coach', {'HX-Request': 'true', 'HX-Target': 'coach-preview'}),
            ('/', {'HX-Request': 'true', 'HX-History-Restore-Request': 'true'}),
        ):
            response = client.get(url, headers=headers)
            assert response.status_code == 200
            assert 'Next up with AI Learning Coach' in response.text
            assert 'href="/ai-learning-coach"' in response.text
            assert CONTENT['title'] not in response.text
            assert 'Saved practice challenge' not in response.text
            assert 'action="/agent/practice"' not in response.text
            assert 'Regenerate' not in response.text
            assert 'Retry AI' not in response.text
        assert len(provider.contexts) == 1


@pytest.mark.parametrize('headers', [{}, {'HX-Request': 'true'}])
def test_generation_stays_in_coach_with_accessible_icon_before_learning_path(tmp_path, headers):
    provider = FakePracticeProvider()
    with TestClient(create_app(database_path=tmp_path / 'icon.db', practice_provider=provider)) as client:
        initial = client.get('/ai-learning-coach')
        assert 'Create a practice challenge</button>' in initial.text
        assert provider.contexts == []
        response = client.post('/agent/practice', data={'return_to': '/'}, headers=headers)
        assert response.status_code == 200
        if not headers:
            assert response.url.path == '/ai-learning-coach'
        assert response.text.index('action="/agent/practice"') < response.text.index('View learning path</a>')
        button = re.search(r'<button[^>]*aria-label="Regenerate for Python"[^>]*>(.*?)</button>', response.text, re.S)
        assert button is not None
        assert '<svg' in button.group(1)
        assert re.sub(r'<[^>]+>', '', button.group(1)).strip() == ''
        assert 'Taking longer than expected' in response.text
        assert '10000' in response.text
        assert 'clearTimeout' in response.text
        assert 'hx-disabled-elt="find button"' in response.text
        for query in ('', '?challenge_id=1'):
            assert client.get('/ai-learning-coach' + query).status_code == 200
        assert len(provider.contexts) == 1


def test_local_retry_icon_and_new_active_step_create_action(tmp_path, monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    with TestClient(create_app(database_path=tmp_path / 'local.db')) as client:
        saved = client.post('/agent/practice')
        assert 'AI credentials are unavailable' in saved.text
        assert 'aria-label="Retry AI for Python"' in saved.text
        assert saved.text.index('aria-label="Retry AI for Python"') < saved.text.index('View learning path</a>')
        client.post('/progress/75')
        page = client.get('/ai-learning-coach')
        assert '>API</h2>' in page.text
        assert 'Saved practice challenge' not in page.text
        assert 'Create a practice challenge</button>' in page.text
        assert 'challenge_id=1' in page.text
