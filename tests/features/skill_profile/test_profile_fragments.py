import json

from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import FakeGoalSkillSuggestionProvider


def test_profile_htmx_update_returns_its_fragment_and_notifies_siblings(
    tmp_path,
) -> None:
    profile_data = {
        "goal": "Build a Node.js service",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
    }
    with TestClient(
        create_app(
            database_path=tmp_path / "learner.db",
            goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]),
        )
    ) as client:
        response = client.put(
            "/profile", data=profile_data, headers={"HX-Request": "true"}
        )
        requirements = client.get("/goal/requirements")
        progress = client.get("/progress/path")

    assert response.status_code == 200
    assert response.headers["HX-Trigger-After-Swap"] == "profileChanged"
    assert 'id="profile"' in response.text
    assert 'id="goal-requirements"' not in response.text
    assert 'id="learning-path"' not in response.text
    assert "Node.js" in requirements.text
    assert "Node.js" in progress.text


def test_htmx_goal_change_fallback_notice_reaches_requirement_fragment(
    tmp_path,
) -> None:
    profile_data = {
        "goal": "Become a more thoughtful collaborator",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
    }
    with TestClient(
        create_app(
            database_path=tmp_path / "learner.db",
            goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider(
                RuntimeError("provider unavailable")
            ),
        )
    ) as client:
        updated = client.put(
            "/profile", data=profile_data, headers={"HX-Request": "true"}
        )
        event = json.loads(updated.headers["HX-Trigger-After-Swap"])
        notice = event["profileChanged"]["requirementNotice"]
        requirements = client.get("/goal/requirements", params={"notice": notice})

    assert "No catalog skills matched this goal" in notice
    assert "No catalog skills matched this goal" in updated.text
    assert "No catalog skills matched this goal" in requirements.text


def test_profile_skill_actions_return_profile_fragment_and_notify_siblings(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        added = client.post(
            "/profile/skills",
            data={"skill_id": "33"},
            headers={"HX-Request": "true"},
        )
        removed = client.delete(
            "/profile/skills/33", headers={"HX-Request": "true"}
        )

    for response in (added, removed):
        assert response.status_code == 200
        assert response.headers["HX-Trigger-After-Swap"] == "profileChanged"
        assert 'id="profile"' in response.text
        assert 'id="goal-requirements"' not in response.text
        assert 'id="learning-path"' not in response.text


def test_profile_forms_return_to_the_editor_with_feedback(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        added = client.post("/profile/skills", data={"skill_id": "75"})
        removed = client.post("/profile/skills/75")
        saved = client.post(
            "/profile", data={"goal": "Build a task-tracker REST API with Python/FastAPI"}
        )

    for response in (added, removed, saved):
        assert [redirect.status_code for redirect in response.history] == [303]
        assert response.url.path == "/profile"
        assert 'role="status"' in response.text
        assert "My Skill Profile" in response.text
    assert 'action="/profile/skills/75"' in added.text
    assert "No skills yet" in saved.text
