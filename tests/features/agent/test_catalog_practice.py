"""Post-implementation verification of local practice through the public flow."""
import json
import re
from html import unescape
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import FakeGoalSkillSuggestionProvider

CATALOG = json.loads((Path(__file__).resolve().parents[3] / 'skills.json').read_text())
SKILLS = {skill['id']: skill for skill in CATALOG}


def prepare_active_skill(client, skill):
    ancestors = []
    parent = skill['parent_id']
    while parent is not None:
        ancestors.append(str(parent))
        parent = SKILLS[parent]['parent_id']
    response = client.post('/profile', data={
        'goal': f"Practice {skill['name']} locally",
        'skill_ids': ancestors,
        'proficiency_levels': ['Basic'] * len(ancestors),
        'years_experience': ['0'] * len(ancestors),
    })
    assert response.status_code == 200


def saved_exercise(response):
    assert response.status_code == 200
    return response.text.split('aria-label="Saved practice challenge"', 1)[1].split('</article>', 1)[0]


@pytest.mark.parametrize('skill', CATALOG, ids=lambda skill: skill['name'])
def test_every_catalog_skill_has_saved_local_practice_without_credentials(tmp_path, monkeypatch, skill):
    monkeypatch.delenv('OPENAI_API_KEY', raising=False)
    database = tmp_path / 'catalog.db'
    provider = FakeGoalSkillSuggestionProvider([skill['id']])
    with TestClient(create_app(database_path=database, goal_skill_suggestion_provider=provider)) as client:
        prepare_active_skill(client, skill)
        headers = {'HX-Request': 'true'} if skill['id'] % 2 else {}
        article = saved_exercise(client.post('/agent/practice', headers=headers))
        visible = unescape(article)
        assert 'Local challenge' in visible
        assert 'AI credentials are unavailable' in visible
        assert f"Skill: {skill['name']}" in visible
        instructions = re.findall(r'<li>(.*?)</li>', article, flags=re.S)
        assert 3 <= len(instructions) <= 5
        assert all(unescape(task).strip() for task in instructions)
        assert int(re.search(r'· (\d+) minutes', visible).group(1)) > 0
        assert 'Expected outcome' in visible
    with TestClient(create_app(database_path=database)) as client:
        restored = saved_exercise(client.get('/ai-learning-coach'))
        assert restored == article


class UnavailablePracticeProvider:
    async def generate_practice(self, context):
        raise OSError('simulated network outage')


@pytest.mark.parametrize(('skill_id', 'title'), [
    (9, 'Build a controlled task editor'),
    (56, 'Implement a Java task service'),
    (14, 'Enforce task integrity in PostgreSQL'),
    (315, 'Analyze task completion patterns'),
    (558, 'Design a structured Responses API request'),
    (17, 'Design an AWS task-service boundary'),
    (521, 'Specify a reliable Playwright task flow'),
    (78, 'Design a task-creation journey'),
    (118, 'Specify a reusable task-card component'),
    (225, 'Prepare a clear Jira delivery board'),
    (60, 'Plan a small task-tracker delivery'),
    (232, 'Plan a goal-focused Scrum Sprint'),
    (743, 'Design a task-handoff workspace'),
])
def test_provider_failure_selects_relevant_skill_exercise(tmp_path, skill_id, title):
    app = create_app(
        database_path=tmp_path / 'offline.db',
        goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([skill_id]),
        practice_provider=UnavailablePracticeProvider(),
    )
    with TestClient(app) as client:
        prepare_active_skill(client, SKILLS[skill_id])
        article = unescape(saved_exercise(client.post('/agent/practice')))
        assert title in article
        assert 'Local challenge' in article
        assert 'AI is unavailable' in article
        assert 'simulated network outage' not in article
