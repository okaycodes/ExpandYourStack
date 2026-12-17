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
        assert "Open readiness quiz" in before.text
        assert provider.contexts == []

        response = client.post("/agent/readiness-quizzes")
        assert response.status_code == 200
        assert response.url.path == "/ai-learning-coach/readiness-quiz"
        assert "Basic question 1" in response.text
        assert "Expert question 5" not in response.text
        assert len(provider.contexts) == 1
        assert provider.contexts[0].active_skill == "Python"
        assert provider.contexts[0].goal == "Build a task-tracker REST API with Python/FastAPI"
        assert {skill.name for skill in provider.contexts[0].held_skills} == {
            "JavaScript", "React.js", "TypeScript"
        }
        coach = client.get("/ai-learning-coach")
        assert "Basic question 1" not in coach.text
        assert "Readiness quiz" in coach.text
        quiz_page = client.get("/ai-learning-coach/readiness-quiz")
        assert "Basic question 1" in quiz_page.text
        assert "AI-generated readiness quiz" in quiz_page.text
        assert "Saved practice challenge" not in quiz_page.text
        assert "Your tasks" not in quiz_page.text

        second = client.get("/ai-learning-coach/readiness-quiz?question=2")
        assert "Intermediate question 2" not in second.text
        assert "Basic question 2" in second.text
        assert "Question 2 of 20" in second.text
        assert 'href="/ai-learning-coach/readiness-quiz?question=1&amp;quiz_id=1"' in second.text
        assert 'href="/ai-learning-coach/readiness-quiz?question=3&amp;quiz_id=1"' in second.text
        assert "Basic question 1" not in second.text

        final = client.get("/ai-learning-coach/readiness-quiz?question=20")
        assert "Expert question 5" in final.text
        assert "Submit quiz" in final.text
        assert "Basic question 1" not in final.text
        assert client.get("/ai-learning-coach/readiness-quiz?question=21").status_code == 404
        answers = {f"answer_{number}": "A" for number in range(1, 21)}
        answers.pop("answer_1")
        submitted = client.post("/agent/readiness-quizzes/1/submit", data=answers, follow_redirects=False)
        assert submitted.status_code == 303
        assert "quiz_submitted=1" in submitted.headers["location"]
        assert client.post("/agent/readiness-quizzes/1/submit", data=answers, follow_redirects=False).status_code == 409
        result = client.get(submitted.headers["location"])
        assert "95% overall" in result.text
        assert "Ready" in result.text
        assert "Question 1: Basic question 1" in result.text
        assert "Correct answer: Option A" in result.text
        assert "Explanation for Basic question 1" in result.text
        assert "Readiness quiz history" in result.text
        assert "<details class=\"practice-history readiness-quiz-history\">" in result.text
        assert "<table>" in result.text
        assert "Mark skill complete" in result.text


def test_passing_result_requires_explicit_server_validated_completion(tmp_path):
    from tests.helpers import SkillTableParser

    with TestClient(create_app(database_path=tmp_path / "quiz-complete.db", quiz_provider=FakeQuizProvider())) as client:
        client.post("/agent/readiness-quizzes")
        before = SkillTableParser()
        before.feed(client.get("/profile").text)
        assert not any(row.startswith("Python ") for row in before.rows)
        client.post("/agent/readiness-quizzes/1/submit", data={f"answer_{i}": "A" for i in range(1, 21)})
        result = client.get("/ai-learning-coach/readiness-quiz?result_id=1")
        assert "Mark skill complete" in result.text
        from html.parser import HTMLParser
        class CompletionAction(HTMLParser):
            action = None
            fields = {}
            inside = False
            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if tag == "form" and (values.get("action") or "").startswith("/agent/readiness-quizzes/"):
                    self.action = values["action"]
                    self.inside = True
                elif self.inside and tag == "input":
                    self.fields[values["name"]] = values.get("value", "")
            def handle_endtag(self, tag):
                if tag == "form": self.inside = False
        form = CompletionAction()
        form.feed(result.text)
        assert form.action is not None
        response = client.post(form.action, data=form.fields)
        assert "Python marked complete." in response.text
        after = SkillTableParser()
        after.feed(client.get("/profile").text)
        assert any("Python Basic 0" in row for row in after.rows)


def test_prior_pass_remains_eligible_after_later_failure_and_stale_form_is_rejected(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "quiz-prior-pass.db", quiz_provider=FakeQuizProvider())) as client:
        client.post("/agent/readiness-quizzes")
        client.post("/agent/readiness-quizzes/1/submit", data={f"answer_{i}": "A" for i in range(1, 21)})
        client.post("/agent/readiness-quizzes")
        client.post("/agent/readiness-quizzes/2/submit", data={f"answer_{i}": "B" for i in range(1, 21)})
        current = client.get("/ai-learning-coach/readiness-quiz?result_id=2")
        assert "Not ready" in current.text
        assert "Mark skill complete" in current.text
        forged = client.post("/agent/readiness-quizzes/results/1/complete", data={
            "goal_id": "1", "skill_id": "430", "step_incarnation": "0" * 32,
        }, follow_redirects=False)
        assert forged.status_code == 409
        assert not forged.headers.get("location", "").endswith("completed_skill=Python")


def test_quiz_history_survives_goal_switch_restart_and_cascades_on_delete(tmp_path):
    from sqlalchemy import text
    from tests.helpers import FakeGoalSkillSuggestionProvider

    database = tmp_path / "quiz-lifecycle.db"
    app = create_app(database_path=database, quiz_provider=FakeQuizProvider(),
                     goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([75]))
    with TestClient(app) as client:
        client.post("/agent/readiness-quizzes")
        client.post("/agent/readiness-quizzes/1/submit", data={f"answer_{i}": "A" for i in range(1, 21)})
        client.post("/progress/75")
        client.post("/goals", data={"goal": "Learn Python for data work"})
        client.post("/agent/readiness-quizzes")
        assert "Learn Python for data work" in client.get("/ai-learning-coach").text
        client.post("/goals/1/activate")
        old_goal_history = client.get("/ai-learning-coach/readiness-quiz?quiz_id=1&result_id=1")
        assert old_goal_history.status_code == 200
        assert "Python" in old_goal_history.text
        assert "Readiness quiz history" in old_goal_history.text
        with app.state.database_engine.connect() as connection:
            assert connection.scalar(text("SELECT count(*) FROM readiness_quiz_results")) == 1

    restarted_app = create_app(database_path=database)
    with TestClient(restarted_app) as client:
        assert client.get("/ai-learning-coach/readiness-quiz?quiz_id=1&result_id=1").status_code == 200
        client.post("/goals/1/activate")
        deleted = client.post("/goals/2/delete")
        assert deleted.status_code == 200
        with restarted_app.state.database_engine.connect() as connection:
            assert connection.scalar(text("SELECT count(*) FROM readiness_quizzes WHERE id=1")) == 1
            assert connection.scalar(text("SELECT count(*) FROM readiness_quizzes WHERE id=2")) == 0
            assert connection.scalar(text("SELECT count(*) FROM readiness_quiz_questions WHERE quiz_id=2")) == 0


def test_readiness_requires_overall_and_every_level_threshold(tmp_path):
    provider = FakeQuizProvider()
    with TestClient(create_app(database_path=tmp_path / "thresholds.db", quiz_provider=provider)) as client:
        client.post("/agent/readiness-quizzes")
        answers = {f"answer_{number}": "A" for number in range(1, 21)}
        # 14/20 overall and 2/5 Basic: total threshold passes but level threshold fails.
        for number in (1, 2, 3):
            answers.pop(f"answer_{number}")
        for number in range(6, 9):
            answers.pop(f"answer_{number}")
        client.post("/agent/readiness-quizzes/1/submit", data=answers)
        result = client.get("/ai-learning-coach/readiness-quiz?result_id=1")
        assert "70% overall" in result.text
        assert "Not ready" in result.text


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
            connection.exec_driver_sql("DROP TABLE readiness_quiz_results")
            connection.exec_driver_sql("ALTER TABLE readiness_quizzes DROP COLUMN submission_json")
            connection.execute(text("UPDATE alembic_version SET version_num='0009_readiness_quizzes'"))

    upgraded_app = create_app(database_path=database)
    with TestClient(upgraded_app) as client:
        assert client.get("/ai-learning-coach").status_code == 200
        with upgraded_app.state.database_engine.connect() as connection:
            columns = {row[1] for row in connection.exec_driver_sql("PRAGMA table_info(readiness_quizzes)")}
            assert "submission_json" in columns
            assert connection.scalar(text("SELECT version_num FROM alembic_version")) == "0011_readiness_quiz_results"

