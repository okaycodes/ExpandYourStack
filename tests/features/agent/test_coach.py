import re

from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import FakeGoalSkillSuggestionProvider

COACH = "/ai-learning-coach"


def recommendation(response):
    assert response.status_code == 200
    assert response.text.count('id="coach-recommendation"') == 1
    heading = re.search(r'<h2 id="coach-recommendation">([^<]+)</h2>', response.text)
    assert heading
    return heading.group(1).strip()


def test_coach_matches_dashboard_and_supports_navigation_without_a_provider(tmp_path):
    provider = FakeGoalSkillSuggestionProvider(RuntimeError("offline"))
    app = create_app(database_path=tmp_path / "coach.db", goal_skill_suggestion_provider=provider)
    with TestClient(app) as client:
        dashboard = client.get("/")
        assert recommendation(dashboard) == "Python"
        assert f'href="{COACH}"' in dashboard.text
        page = client.get(COACH)
        workspace = client.get(COACH, headers={"HX-Request": "true", "HX-Target": "workspace"})
        restored = client.get(
            COACH, headers={"HX-Request": "true", "HX-History-Restore-Request": "true"}
        )
        assert "<html" in page.text and "<html" in restored.text
        assert "<html" not in workspace.text
        for response in (page, workspace, restored):
            assert recommendation(response) == "Python"
            assert f'href="{COACH}" aria-current="page"' in response.text
            assert response.text.count('<main id="workspace">') == 1
            assert "Build a task-tracker REST API with Python/FastAPI" in response.text
            assert 'action="/agent/practice"' in response.text
        assert provider.calls == []


def preview(client):
    response = client.get(COACH, headers={"HX-Request": "true", "HX-Target": "coach-preview"})
    assert "<main" not in response.text
    assert "<nav" not in response.text
    return response


def test_preview_tracks_progress_and_manual_changes_without_suggesting_skills(tmp_path):
    provider = FakeGoalSkillSuggestionProvider([33])
    db = tmp_path / "coach.db"
    with TestClient(create_app(database_path=db, goal_skill_suggestion_provider=provider)) as client:
        assert recommendation(preview(client)) == "Python"
        client.post("/progress/13")
        assert recommendation(preview(client)) == "Python"
        client.post("/progress/75")
        assert recommendation(preview(client)) == "API"
        client.post("/progress/221")
        assert recommendation(preview(client)) == "REST API"
        assert recommendation(client.get("/?selected=13")) == "REST API"
        assert recommendation(client.get(COACH)) == "REST API"
        client.post("/goal/skills/377")
        assert recommendation(preview(client)) == "FastAPI"
        client.delete("/profile/skills/75")
        assert recommendation(preview(client)) == "Python"
        assert provider.calls == []
        client.post("/profile/goal", data={"goal": "Build a Node.js service"})
        assert recommendation(preview(client)) == "Node.js"
        assert recommendation(client.get(COACH)) == "Node.js"
        assert len(provider.calls) == 1

    with TestClient(create_app(database_path=db)) as client:
        assert recommendation(client.get(COACH)) == "Node.js"


def test_coach_distinguishes_completed_and_empty_paths(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with TestClient(create_app(database_path=tmp_path / "coach.db")) as client:
        for skill in (75, 221, 377, 430, 92, 277, 414):
            client.delete(f"/goal/skills/{skill}")
        client.post("/progress/13")
        for response in (client.get("/"), preview(client), client.get(COACH)):
            assert recommendation(response) == "All requirements complete"
        client.delete("/goal/skills/13")
        for response in (client.get("/"), preview(client), client.get(COACH)):
            assert recommendation(response) == "Add a goal skill to get started"
            assert 'href="/skill-gap-analysis#goal-skill-search"' in response.text
