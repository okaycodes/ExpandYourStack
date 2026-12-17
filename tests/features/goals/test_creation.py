from fastapi.testclient import TestClient
import pytest
from sqlalchemy import event
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app.main import create_app
from tests.helpers import FakeGoalSkillSuggestionProvider, SkillTableParser

DEMO = "Build a task-tracker REST API with Python/FastAPI"


def test_dashboard_creates_goal_and_keeps_previous_goal_after_restart(tmp_path):
    path = tmp_path / "goals.db"
    provider = FakeGoalSkillSuggestionProvider([33])
    with TestClient(create_app(database_path=path, goal_skill_suggestion_provider=provider)) as client:
        response = client.post("/profile/goal", data={"goal": "Learn Node.js"})
        assert response.status_code == 200
        saved = client.get("/goals").text
        assert DEMO in saved
        assert "Learn Node.js" in saved
        assert saved.count("Active goal") == 1
        assert "Node.js" in client.get("/goal/requirements").text
        profile = SkillTableParser()
        profile.feed(client.get("/profile").text)
        assert profile.rows == ["JavaScript Intermediate 2 years", "React.js Basic 0 years", "TypeScript Basic 0 years"]
    with TestClient(create_app(database_path=path, goal_skill_suggestion_provider=provider)) as client:
        saved = client.get("/goals").text
        assert DEMO in saved and "Learn Node.js" in saved
        assert "Node.js" in client.get("/goal/requirements").text
        assert len(provider.calls) == 1


@pytest.mark.parametrize("url", ["/profile/goal", "/goals"])
@pytest.mark.parametrize("headers", [{"Accept": "text/html"}, {"HX-Request": "true"}])
def test_failed_requirement_save_keeps_previous_goal_and_retry_draft(tmp_path, url, headers):
    app = create_app(database_path=tmp_path / "rollback.db", goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]))
    with TestClient(app, raise_server_exceptions=False) as client:
        before = client.get("/goals").text

        def fail_requirements(connection, cursor, statement, parameters, context, many):
            if statement.startswith("INSERT INTO goal_requirement_sets"):
                raise OperationalError(statement, parameters, RuntimeError("write failed"))

        event.listen(app.state.database_engine, "before_cursor_execute", fail_requirements)
        try:
            response = client.post(url, data={"goal": "Learn Node.js"}, headers=headers)
        finally:
            event.remove(app.state.database_engine, "before_cursor_execute", fail_requirements)
        assert response.status_code == 503
        assert "try again" in response.text.lower()
        assert "HX-Trigger-After-Swap" not in response.headers
        if "HX-Request" not in headers:
            assert ">Learn Node.js</textarea>" in response.text
        assert client.get("/goals").text == before
        assert DEMO in client.get("/").text
        assert "FastAPI" in client.get("/goal/requirements").text


@pytest.mark.parametrize("headers", [{}, {"HX-Request": "true"}])
def test_unmatched_goal_starts_empty_and_stays_empty_on_restart(tmp_path, headers):
    path = tmp_path / "unmatched.db"
    provider = FakeGoalSkillSuggestionProvider(RuntimeError("offline"))
    with TestClient(create_app(database_path=path, goal_skill_suggestion_provider=provider)) as client:
        client.post("/goal/skills", data={"skill_id": 33})
        response = client.post("/profile/goal", data={"goal": "Become a thoughtful collaborator"}, headers=headers)
        assert response.status_code == 200
        assert "No catalog skills matched this goal" in response.text
        assert "empty" in response.text.lower()
        assert "No goal requirements" in client.get("/learning-path").text
        assert "Node.js" not in client.get("/goal/requirements").text
    with TestClient(create_app(database_path=path, goal_skill_suggestion_provider=provider)) as client:
        assert "No goal requirements" in client.get("/learning-path").text
        assert DEMO in client.get("/goals").text
        assert len(provider.calls) == 1


@pytest.mark.parametrize("headers", [{"Accept": "text/html"}, {"HX-Request": "true"}])
def test_add_goal_from_goals_and_retry_invalid_input(tmp_path, headers):
    provider = FakeGoalSkillSuggestionProvider([75])
    with TestClient(create_app(database_path=tmp_path / "add.db", goal_skill_suggestion_provider=provider)) as client:
        page = client.get("/goals").text
        assert "Add goal" in page
        assert 'action="/goals"' in page
        assert "Cancel" in page
        invalid = client.post("/goals", data={"goal": "  "}, headers=headers)
        assert invalid.status_code == 422
        assert "Enter a learning goal" in invalid.text
        assert provider.calls == []
        response = client.post("/goals", data={"goal": "  Learn Python  "}, headers=headers)
        assert response.status_code == 200
        assert "Goal saved." in response.text
        assert "Learn Python" in response.text and DEMO in response.text
        assert 'aria-current="page"' in response.text
        if "HX-Request" in headers:
            assert "<html" not in response.text
        else:
            assert response.history[0].status_code == 303
            assert response.url.path == "/goals"
        assert "Learn Python" in client.get("/").text
        assert "Python" in client.get("/learning-path").text
        assert len(provider.calls) == 1


def test_unchanged_goals_save_preserves_identity_and_manual_requirements(tmp_path):
    provider = FakeGoalSkillSuggestionProvider([33])
    app = create_app(database_path=tmp_path / "same.db", goal_skill_suggestion_provider=provider)
    with TestClient(app) as client:
        client.post("/goal/skills", data={"skill_id": 33})
        response = client.post("/goals", data={"goal": f"  {DEMO}  "})
        assert response.status_code == 200
        assert client.get("/goals").text.count(DEMO) == 1
        assert "Node.js" in client.get("/goal/requirements").text
        assert provider.calls == []


@pytest.mark.parametrize("suggestion", ["malformed", [430, 999999], [], [33, 33], RuntimeError("offline")])
def test_goals_creation_falls_back_to_only_catalog_matches(tmp_path, suggestion):
    provider = FakeGoalSkillSuggestionProvider(suggestion)
    with TestClient(create_app(database_path=tmp_path / "fallback.db", goal_skill_suggestion_provider=provider)) as client:
        response = client.post("/goals", data={"goal": "Learn Node.js"})
        assert response.status_code == 200
        requirements = client.get("/goal/requirements").text
        assert "Node.js" in requirements and "JavaScript" in requirements
        assert "FastAPI" not in requirements
        assert "1 of 2 skills (50%)" in client.get("/").text


def test_new_goal_keeps_old_requirement_rows_and_profile_details(tmp_path):
    provider = FakeGoalSkillSuggestionProvider([75])
    app = create_app(database_path=tmp_path / "history.db", goal_skill_suggestion_provider=provider)
    with TestClient(app) as client:
        client.put("/profile/skills/26", data={"proficiency": "Expert", "years_experience": 8})
        client.post("/goal/skills", data={"skill_id": 33})
        # Goal history is not navigable until ticket 03; use the agreed schema seam
        # to check retained relationships without adding a history API for this test.
        with app.state.database_engine.connect() as connection:
            old_goal = connection.execute(text("SELECT active_goal_id FROM learner_profiles")).scalar_one()
            old_requirements = connection.execute(text("SELECT skill_id FROM goal_skills WHERE goal_id = :goal ORDER BY skill_id"), {"goal": old_goal}).scalars().all()
        client.post("/goals", data={"goal": "Learn Python"})
        client.post("/goal/skills", data={"skill_id": 13})
        with app.state.database_engine.connect() as connection:
            assert connection.execute(text("SELECT skill_id FROM goal_skills WHERE goal_id = :goal ORDER BY skill_id"), {"goal": old_goal}).scalars().all() == old_requirements
        profile = SkillTableParser()
        profile.feed(client.get("/profile").text)
        assert "TypeScript Expert 8 years" in profile.rows
        assert "Python" in client.get("/ai-learning-coach").text


@pytest.mark.parametrize("url", ["/goals", "/profile/goal"])
def test_slow_suggestion_does_not_block_another_goal_save(tmp_path, url):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event, Lock

    from sqlalchemy import event

    started = Event()
    release = Event()
    call_lock = Lock()

    class SlowFirstSuggestion:
        def __init__(self):
            self.calls = 0

        def suggest_goal_skill_ids(self, goal, catalog):
            with call_lock:
                self.calls += 1
                call = self.calls
            if call == 1:
                started.set()
                assert release.wait(timeout=3)
            return [33]

    provider = SlowFirstSuggestion()
    app = create_app(
        database_path=tmp_path / "concurrent-goals.db",
        goal_skill_suggestion_provider=provider,
    )

    def shorten_sqlite_lock_wait(connection, _record):
        connection.execute("PRAGMA busy_timeout=100")

    event.listen(app.state.database_engine, "connect", shorten_sqlite_lock_wait)
    with TestClient(app, raise_server_exceptions=False) as client:
        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(
                client.post, url, data={"goal": "Build a commerce tool"}
            )
            assert started.wait(timeout=2)
            second = executor.submit(
                client.post, url, data={"goal": "Learn another stack"}
            )
            second_response = second.result(timeout=2)
            release.set()
            first_response = first.result(timeout=3)

    assert second_response.status_code == 200
    assert first_response.status_code == 200
