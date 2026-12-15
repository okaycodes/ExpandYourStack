from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import LearningPathParser


def test_dashboard_shows_prerequisite_first_learning_path_in_phase_order(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        response = client.get("/")

    parser = LearningPathParser()
    parser.feed(response.text)

    assert response.status_code == 200
    assert parser.steps == [
        ("Python", "Active"),
        ("API", "Pending"),
        ("REST API", "Pending"),
        ("FastAPI", "Pending"),
        ("SQL", "Pending"),
        ("SQLite", "Pending"),
        ("QA", "Pending"),
        ("Automation Testing", "Pending"),
        ("Docker", "Pending"),
    ]


def test_unclassified_requirements_follow_mapped_skills_in_alphabetical_order(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        client.post("/goal/skills", data={"skill_id": "56", "q": ""})
        client.post("/goal/skills", data={"skill_id": "90", "q": ""})
        response = client.get("/")

    parser = LearningPathParser()
    parser.feed(response.text)

    assert response.status_code == 200
    assert parser.steps[-2:] == [("C++", "Pending"), ("Java", "Pending")]
