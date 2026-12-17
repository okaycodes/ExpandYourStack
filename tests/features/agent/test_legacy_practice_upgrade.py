"""The already-applied original 0005 schema must upgrade without losing history."""
import sqlite3

from fastapi.testclient import TestClient

from app.main import create_app


def test_original_0006_database_opens_saves_and_retains_history(tmp_path):
    database = tmp_path / "legacy.db"
    with TestClient(create_app(database_path=database)) as client:
        assert client.post("/agent/practice").status_code == 200

    # Recreate the published pre-incarnation shape, rather than asking the
    # corrected historical migration to generate a schema it no longer emits.
    with sqlite3.connect(database) as connection:
        connection.executescript("""
            PRAGMA foreign_keys=OFF;
            DROP TABLE readiness_quiz_results;
            DROP TABLE readiness_quiz_questions;
            DROP TABLE readiness_quizzes;
            ALTER TABLE challenge_tasks DROP COLUMN done;
            CREATE TABLE old_steps (
                id INTEGER PRIMARY KEY, path_id INTEGER NOT NULL,
                skill_id INTEGER NOT NULL, UNIQUE(path_id, skill_id),
                FOREIGN KEY(path_id) REFERENCES learning_paths(id) ON DELETE CASCADE);
            INSERT INTO old_steps SELECT id, path_id, skill_id FROM learning_path_steps;
            CREATE TABLE old_challenges (
                id INTEGER PRIMARY KEY, step_id INTEGER NOT NULL,
                title VARCHAR NOT NULL, introduction VARCHAR NOT NULL, expected_outcome VARCHAR NOT NULL,
                estimated_minutes INTEGER NOT NULL CHECK(estimated_minutes > 0), source VARCHAR NOT NULL,
                created_at DATETIME NOT NULL, fallback_reason VARCHAR,
                FOREIGN KEY(step_id) REFERENCES learning_path_steps(id) ON DELETE CASCADE);
            INSERT INTO old_challenges SELECT id, step_id, title, introduction, expected_outcome,
                estimated_minutes, source, created_at, fallback_reason FROM practice_challenges;
            DROP TABLE practice_challenges;
            DROP TABLE learning_path_steps;
            ALTER TABLE old_steps RENAME TO learning_path_steps;
            ALTER TABLE old_challenges RENAME TO practice_challenges;
            UPDATE alembic_version SET version_num='0006_practice_fallback_reason';
        """)
        tables = ("learner_profiles", "profile_skills", "goals", "goal_skills", "learning_paths",
                  "learning_path_steps", "practice_challenges", "challenge_tasks")
        columns = {table: ",".join(row[1] for row in connection.execute(f"PRAGMA table_info({table})")) for table in tables}
        before = {table: connection.execute(f"SELECT {columns[table]} FROM {table} ORDER BY 1").fetchall() for table in tables}

    app = create_app(database_path=database)
    with TestClient(app) as client:
        assert client.get("/").status_code == 200
        assert "Build a Python task list" in client.get("/ai-learning-coach").text
        assert "Build a Python task list" in client.get("/ai-learning-coach").text
        with sqlite3.connect(database) as connection:
            assert {table: connection.execute(f"SELECT {columns[table]} FROM {table} ORDER BY 1").fetchall() for table in tables} == before
            assert not connection.execute("PRAGMA foreign_key_check").fetchall()
            assert connection.execute("SELECT count(*) FROM learning_path_steps WHERE incarnation IS NULL OR incarnation = ''").fetchone() == (0,)
            assert connection.execute("SELECT count(*) FROM practice_challenges c JOIN learning_path_steps s ON c.step_id=s.id AND c.step_incarnation=s.incarnation").fetchone() == (1,)
            foreign_keys = connection.execute("PRAGMA foreign_key_list(practice_challenges)").fetchall()
            assert {(row[3], row[4], row[6]) for row in foreign_keys} == {
                ("step_id", "id", "CASCADE"), ("step_incarnation", "incarnation", "CASCADE")}
        assert client.post("/agent/practice").status_code == 200
    with TestClient(create_app(database_path=database)) as client:
        assert client.get("/").status_code == 200
        assert "Build a Python task list" in client.get("/ai-learning-coach").text
        with sqlite3.connect(database) as connection:
            assert connection.execute("SELECT count(*) FROM practice_challenges").fetchone() == (2,)
            connection.execute("PRAGMA foreign_keys=ON")
            connection.execute("DELETE FROM learning_paths")
            assert connection.execute("SELECT count(*) FROM practice_challenges").fetchone() == (0,)
            assert connection.execute("SELECT count(*) FROM challenge_tasks").fetchone() == (0,)
