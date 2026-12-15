import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.features.skill_profile.test_skill_profile import SkillCardParser
from tests.helpers import FakeGoalSkillSuggestionProvider

DEMO = "Build a task-tracker REST API with Python/FastAPI"
HTMX = {"HX-Request": "true"}


@pytest.mark.parametrize("headers", [{}, HTMX])
def test_goal_only_save_keeps_skills_and_refreshes_requirements(tmp_path, headers):
    provider = FakeGoalSkillSuggestionProvider([33])
    app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )
    with TestClient(app) as client:
        client.post("/profile", data={
            "goal": DEMO,
            "skill_ids": ["7", "26", "9"],
            "proficiency_levels": ["Intermediate", "Expert", "Advanced"],
            "years_experience": ["2", "8", "4"],
        })
        response = client.post(
            "/profile/goal", data={"goal": "Build a service"}, headers=headers
        )
        if headers:
            assert response.headers["HX-Trigger-After-Swap"] == "profileChanged"
        else:
            assert response.history[0].status_code == 303
            assert response.url.path == "/"
        assert "Goal saved." in response.text
        assert [goal for goal, _ in provider.calls] == ["Build a service"]
        dashboard = client.get("/").text
        assert "Build a service" in dashboard
        assert "1 of 2 skills (50%)" in dashboard
        cards = SkillCardParser()
        cards.feed(client.get("/profile").text)
        assert set(cards.cards) == {
            "JavaScript Intermediate 2 years of experience",
            "TypeScript Expert 8 years of experience",
            "React.js Advanced 4 years of experience",
        }


@pytest.mark.parametrize("url", ["/profile", "/profile/goal"])
def test_blank_goal_is_retryable_and_changes_nothing(tmp_path, url):
    provider = FakeGoalSkillSuggestionProvider([33])
    app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )
    with TestClient(app) as client:
        before = client.get("/profile").text
        response = client.post(url, data={"goal": "   "}, headers=HTMX)
        assert response.status_code == 422
        assert "HX-Trigger-After-Swap" not in response.headers
        assert client.get("/profile").text == before
        assert provider.calls == []


@pytest.mark.parametrize("url", ["/profile", "/profile/goal"])
def test_trimmed_same_goal_keeps_manual_requirements(tmp_path, url):
    provider = FakeGoalSkillSuggestionProvider([33])
    app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )
    with TestClient(app) as client:
        client.post("/goal/skills", data={"skill_id": "33"})
        response = client.post(url, data={"goal": f"  {DEMO}  "})
        assert response.status_code == 200
        assert provider.calls == []
        assert "Node.js" in client.get("/goal/requirements").text
        assert f">{DEMO}</textarea>" in client.get("/profile").text


@pytest.mark.parametrize("url", ["/profile", "/profile/goal"])
def test_multiline_goal_preserves_manual_requirements_across_submission_modes(tmp_path, url):
    provider = FakeGoalSkillSuggestionProvider([33])
    app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )
    with TestClient(app) as client:
        client.post("/profile/goal", data={"goal": "Learn\r\nNode.js"})
        client.post("/goal/skills", data={"skill_id": "430"})
        assert "FastAPI" in client.get("/goal/requirements").text
        response = client.post(url, data={"goal": "Learn\nNode.js"}, headers=HTMX)
        assert response.status_code == 200
        assert len(provider.calls) == 1
        assert "FastAPI" in client.get("/goal/requirements").text


@pytest.mark.parametrize("headers", [{}, HTMX])
def test_no_match_preserves_manual_requirements_and_explains_why(tmp_path, headers):
    app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider(RuntimeError()),
    )
    with TestClient(app) as client:
        client.post("/goal/skills", data={"skill_id": "33"})
        response = client.post(
            "/profile/goal",
            data={"goal": "Become a more thoughtful collaborator"},
            headers=headers,
        )
        notice = "No catalog skills matched this goal"
        assert notice in response.text
        if headers:
            assert response.headers["HX-Trigger-After-Swap"] == "profileChanged"
        assert response.text.count(notice) == 1
        assert "Node.js" in client.get("/goal/requirements").text


def test_dashboard_offers_prefilled_goal_only_dialog(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        page = client.get("/").text
        assert "<dialog" in page
        assert "Edit goal" in page
        assert f">{DEMO}</textarea>" in page
        assert 'action="/profile/goal"' in page
        assert 'hx-post="/profile/goal"' in page
        assert "Changing your goal generates a new set of requirements." in page
        assert "Cancel" in page
        assert "Save" in page


@pytest.mark.parametrize("suggestion", ["malformed", [430, 999999], RuntimeError()])
def test_rejected_suggestion_uses_only_catalog_matches(tmp_path, suggestion):
    app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider(suggestion),
    )
    with TestClient(app) as client:
        saved = client.post(
            "/profile/goal", data={"goal": "Learn Node.js"}, headers=HTMX
        )
        assert saved.status_code == 200
        requirements = client.get("/goal/requirements").text
        assert "Node.js" in requirements
        assert "JavaScript" in requirements
        assert "FastAPI" not in requirements
        assert "1 of 2 skills (50%)" in client.get("/").text


def test_missing_credentials_restore_demo_requirements(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("OPENAI_ADMIN_KEY", raising=False)
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        initial = client.get("/goal/requirements").text
        saved = client.post("/profile/goal", data={"goal": "Learn JavaScript"})
        assert "1 of 1 skill (100%)" in saved.text
        restored = client.post("/profile/goal", data={"goal": f"  {DEMO}  "})
        assert "0 of 9 skills (0%)" in restored.text
        assert client.get("/goal/requirements").text == initial


@pytest.mark.parametrize("goal", [" ", ""])
def test_html_validation_retries_only_the_goal(tmp_path, goal):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        response = client.post(
            "/profile/goal", data={"goal": goal}, headers={"Accept": "text/html"}
        )
        assert response.history[0].status_code == 303
        assert response.url.path == "/"
        assert "Enter a learning goal." in response.text
        assert 'action="/profile/goal"' in response.text
        assert 'name="skill_ids"' not in response.text
        assert DEMO in client.get("/").text
