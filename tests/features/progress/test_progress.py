from fastapi.testclient import TestClient

from app.main import create_app
from tests.features.skill_profile.test_skill_profile import SkillCardParser
from tests.helpers import LearningPathParser


def test_completing_out_of_order_updates_only_the_held_path_step(tmp_path) -> None:
    with TestClient(
        create_app(database_path=tmp_path / "learner.db"), follow_redirects=False
    ) as client:
        completed = client.post("/progress/13")
        first_response = client.get("/learning-path")
        next_completed = client.post("/progress/75")
        response = client.get("/learning-path")

    parser = LearningPathParser()
    parser.feed(response.text)
    steps = dict(parser.steps)
    first_parser = LearningPathParser()
    first_parser.feed(first_response.text)
    first_steps = dict(first_parser.steps)

    assert completed.status_code == 303
    assert next_completed.status_code == 303
    assert first_steps["Python"] == "Active"
    assert steps["Docker"] == "Completed"
    assert steps["Python"] == "Completed"
    assert steps["API"] == "Active"


def test_learning_path_statuses_rederive_from_profile_after_restart(tmp_path) -> None:
    database_path = tmp_path / "learner.db"
    with TestClient(
        create_app(database_path=database_path), follow_redirects=False
    ) as client:
        completed = client.post("/progress/13")

    with TestClient(create_app(database_path=database_path)) as restarted_client:
        response = restarted_client.get("/learning-path")

    parser = LearningPathParser()
    parser.feed(response.text)

    assert completed.status_code == 303
    assert response.status_code == 200
    assert dict(parser.steps)["Docker"] == "Completed"
    assert dict(parser.steps)["Python"] == "Active"


def test_path_shows_all_complete_when_every_requirement_is_held(tmp_path) -> None:
    requirement_ids = (75, 221, 377, 430, 92, 277, 386, 414, 13)
    with TestClient(
        create_app(database_path=tmp_path / "learner.db"), follow_redirects=False
    ) as client:
        for skill_id in requirement_ids:
            response = client.post(f"/progress/{skill_id}")
            assert response.status_code == 303
        dashboard = client.get("/")
        full = client.get("/learning-path")
        assert "All requirements complete." in full.text
        assert "9 / 9 completed" in full.text
        assert 'data-status="Active"' not in full.text

    parser = LearningPathParser()
    parser.feed(dashboard.text)

    assert dashboard.status_code == 200
    assert "All requirements complete." in dashboard.text
    assert parser.steps
    assert all(status == "Completed" for _, status in parser.steps)


def test_path_empty_state_links_to_requirement_skill_search(tmp_path) -> None:
    goal_skill_ids = (75, 221, 377, 430, 92, 277, 13, 414)
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        for skill_id in goal_skill_ids:
            removed = client.request("DELETE", f"/goal/skills/{skill_id}", data={"q": ""})
            assert removed.status_code == 200
        response = client.get("/")
        full = client.get("/learning-path")
        assert 'href="/#goal-skill-search"' in full.text
        assert 'data-status="Active"' not in full.text

    parser = LearningPathParser()
    parser.feed(response.text)

    assert response.status_code == 200
    assert parser.steps == []
    assert "No goal requirements are selected yet." in response.text
    assert 'href="#goal-skill-search"' in response.text


def test_requirement_removal_and_readdition_derive_path_from_profile_state(
    tmp_path,
) -> None:
    with TestClient(
        create_app(database_path=tmp_path / "learner.db"), follow_redirects=False
    ) as client:
        client.post("/progress/13")
        client.request("DELETE", "/goal/skills/13", data={"q": ""})
        without_docker = client.get("/learning-path")
        client.post("/goal/skills", data={"skill_id": "13", "q": ""})
        with_docker_again = client.get("/learning-path")

    removed_parser = LearningPathParser()
    removed_parser.feed(without_docker.text)
    restored_parser = LearningPathParser()
    restored_parser.feed(with_docker_again.text)

    assert all(name != "Docker" for name, _ in removed_parser.steps)
    assert dict(restored_parser.steps)["Docker"] == "Completed"


def test_profile_skill_addition_and_removal_recalculate_path_statuses(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        added = client.post("/profile/skills", data={"skill_id": "75"})
        with_python = LearningPathParser()
        with_python.feed(client.get("/").text)
        removed = client.request("DELETE", "/profile/skills/75")
        without_python = LearningPathParser()
        without_python.feed(removed.text)

    assert added.status_code == 200
    assert dict(with_python.steps)["Python"] == "Completed"
    assert dict(with_python.steps)["API"] == "Active"
    assert [redirect.status_code for redirect in removed.history] == [303]
    assert removed.url.path == "/"
    assert removed.status_code == 200
    assert dict(without_python.steps)["Python"] == "Active"
    assert dict(without_python.steps)["API"] == "Pending"


def test_repeated_completion_keeps_the_learners_edited_skill(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        client.post("/progress/75")
        client.post(
            "/profile",
            data={
                "goal": "Build a task-tracker REST API with Python/FastAPI",
                "skill_ids": ["75"],
                "proficiency_levels": ["Expert"],
                "years_experience": ["6"],
            },
        )
        for data in ({"full_path": "true"}, {}):
            result = client.post("/progress/75", data=data, headers={"HX-Request": "true"})
            assert "1 / 9 completed" in result.text
        cards = SkillCardParser()
        cards.feed(client.get("/profile").text)
        assert list(cards.cards) == ["Python Expert 6 years of experience"]


def test_stale_completion_offers_recovery_without_recording_progress(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        client.request("DELETE", "/goal/skills/13", data={"q": ""})
        htmx = client.post("/progress/13", headers={"HX-Request": "true"})
        assert htmx.status_code == 422
        assert "HX-Trigger-After-Swap" not in htmx.headers
        for data, destination in (({}, "/"), ({"full_path": "true"}, "/learning-path")):
            page = client.post("/progress/13", data=data, headers={"Accept": "text/html"})
            assert page.url.path == destination
            assert "This skill is no longer required" in page.text
            assert "0 / 8 completed" in page.text
            assert "marked complete." not in page.text
