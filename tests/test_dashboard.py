from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import FakeGoalSkillSuggestionProvider


def test_profile_update_redirects_to_dashboard_with_fallback_notice(tmp_path) -> None:
    app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider(
            RuntimeError("provider unavailable")
        ),
    )
    goal = "Become a more thoughtful collaborator"
    with TestClient(app, follow_redirects=False) as client:
        saved = client.put("/profile", data={"goal": goal})
        assert saved.status_code == 303
        overview = client.get(saved.headers["location"])

    assert overview.url.path == "/"
    assert overview.status_code == 200
    assert goal in overview.text
    assert "No catalog skills matched this goal" in overview.text
    assert 'id="learning-path"' in overview.text
    assert 'id="goal-requirements"' in overview.text


def test_dashboard_panels_are_available_from_their_own_routes(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        profile = client.get("/profile")
        requirements = client.get("/goal/requirements")
        progress = client.get("/progress/path")

    assert profile.status_code == 200
    assert 'id="profile"' in profile.text
    assert 'id="goal-requirements"' not in profile.text
    assert 'id="learning-path"' not in profile.text
    assert requirements.status_code == 200
    assert 'id="goal-requirements"' in requirements.text
    assert 'id="profile"' not in requirements.text
    assert 'id="learning-path"' not in requirements.text
    assert progress.status_code == 200
    assert 'id="learning-path"' in progress.text
    assert 'id="profile"' not in progress.text
    assert 'id="goal-requirements"' not in progress.text


def test_dashboard_panels_refetch_on_their_sibling_update_events(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        response = client.get("/")
        profile = client.get("/profile")

    assert 'hx-get="/profile"' in profile.text
    assert 'hx-trigger="progressChanged from:body"' in profile.text
    assert 'hx-get="/goal/requirements"' in response.text
    assert 'profileChanged from:body, progressChanged from:body' in response.text
    assert "event.detail?.requirementNotice" in response.text
    assert 'hx-get="/progress/path"' in response.text
    assert 'profileChanged from:body, goalRequirementsChanged from:body' in response.text


def test_regular_profile_requirement_and_completion_forms_redirect(tmp_path) -> None:
    profile_data = {
        "goal": "Build a task-tracker REST API with Python/FastAPI",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
    }
    with TestClient(
        create_app(
            database_path=tmp_path / "learner.db",
            goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]),
        ),
        follow_redirects=False,
    ) as client:
        profile = client.post("/profile", data=profile_data)
        profile_skill = client.post("/profile/skills", data={"skill_id": "33"})
        goal_skill = client.post("/goal/skills", data={"skill_id": "56"})
        removed_goal_skill = client.post("/goal/skills/56", data={"q": ""})
        completion = client.post("/progress/75")

    assert profile.status_code == 303
    assert profile_skill.status_code == 303
    assert goal_skill.status_code == 303
    assert removed_goal_skill.status_code == 303
    assert completion.status_code == 303
