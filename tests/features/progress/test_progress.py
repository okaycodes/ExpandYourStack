from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import LearningPathParser


def test_completing_out_of_order_updates_only_the_held_path_step(tmp_path) -> None:
    with TestClient(
        create_app(database_path=tmp_path / "learner.db"), follow_redirects=False
    ) as client:
        completed = client.post("/progress/13")
        first_response = client.get("/")
        next_completed = client.post("/progress/75")
        response = client.get("/")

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
        response = restarted_client.get("/")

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
        without_docker = client.get("/")
        client.post("/goal/skills", data={"skill_id": "13", "q": ""})
        with_docker_again = client.get("/")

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
