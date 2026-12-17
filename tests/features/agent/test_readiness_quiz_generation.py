from fastapi.testclient import TestClient
from sqlalchemy import text

from app.main import create_app


def valid_quiz():
    levels = ("Basic", "Intermediate", "Advanced", "Expert")
    return {
        "questions": [
            {
                "level": level,
                "prompt": f"{level} question {index}",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_option": "A",
                "explanation": f"Explanation for {level} question {index}",
            }
            for level in levels
            for index in range(1, 6)
        ]
    }


class FakeQuizProvider:
    def __init__(self, result=None, error=None):
        self.result = valid_quiz() if result is None else result
        self.error = error
        self.contexts = []

    async def generate_quiz(self, context):
        self.contexts.append(context)
        if self.error:
            raise self.error
        return self.result


def test_coach_generates_and_saves_complete_contextual_readiness_quiz(tmp_path):
    provider = FakeQuizProvider()
    app = create_app(database_path=tmp_path / "quiz.db", quiz_provider=provider)
    with TestClient(app) as client:
        before = client.get("/ai-learning-coach")
        assert "Generate readiness quiz" in before.text
        assert provider.contexts == []

        response = client.post("/agent/readiness-quizzes")
        assert response.status_code == 200
        assert "Basic question 1" in response.text
        assert "Expert question 5" not in response.text
        assert "AI-generated readiness quiz" in response.text
        assert len(provider.contexts) == 1
        assert provider.contexts[0].active_skill == "Python"
        assert provider.contexts[0].goal == "Build a task-tracker REST API with Python/FastAPI"
        assert {skill.name for skill in provider.contexts[0].held_skills} == {
            "JavaScript", "React.js", "TypeScript"
        }
        assert "Basic question 1" in client.get("/ai-learning-coach").text

        second = client.get("/ai-learning-coach?question=2")
        assert "Intermediate question 2" not in second.text
        assert "Basic question 2" in second.text
        assert "Question 2 of 20" in second.text
        assert 'href="/ai-learning-coach?question=1&amp;quiz_id=1"' in second.text
        assert 'href="/ai-learning-coach?question=3&amp;quiz_id=1"' in second.text
        assert "Basic question 1" not in second.text

        final = client.get("/ai-learning-coach?question=20")
        assert "Expert question 5" in final.text
        assert "Submit quiz" in final.text
        assert "Basic question 1" not in final.text
        assert client.get("/ai-learning-coach?question=21").status_code == 404
        submitted = client.post("/agent/readiness-quizzes/1/submit", data={"answer_20": "A"}, follow_redirects=False)
        assert submitted.status_code == 303
        assert "quiz_submitted=1" in submitted.headers["location"]
        assert client.post("/agent/readiness-quizzes/1/submit", data={"answer_20": "A"}, follow_redirects=False).status_code == 409


def test_invalid_quiz_output_does_not_replace_existing_saved_quiz(tmp_path):
    provider = FakeQuizProvider()
    app = create_app(database_path=tmp_path / "invalid-quiz.db", quiz_provider=provider)
    with TestClient(app) as client:
        first = client.post("/agent/readiness-quizzes")
        assert "Basic question 1" in first.text
        provider.result = {"questions": []}

        failed = client.post("/agent/readiness-quizzes")
        assert "Could not generate quiz" in failed.text
        assert "Basic question 1" in failed.text
        assert "question" in failed.text


def test_database_at_quiz_revision_upgrades_submission_column_and_coach_loads(tmp_path):
    database = tmp_path / "revision-0009.db"
    app = create_app(database_path=database)
    with TestClient(app):
        with app.state.database_engine.begin() as connection:
            connection.exec_driver_sql("ALTER TABLE readiness_quizzes DROP COLUMN submission_json")
            connection.execute(text("UPDATE alembic_version SET version_num='0009_readiness_quizzes'"))

    with TestClient(create_app(database_path=database)) as client:
        assert client.get("/ai-learning-coach").status_code == 200
        with client.app.state.database_engine.connect() as connection:
            columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(readiness_quizzes)")}
            assert "submission_json" in columns
            assert connection.scalar(text("SELECT version_num FROM alembic_version")) == "0010_readiness_quiz_submissions"

