from fastapi.testclient import TestClient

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

