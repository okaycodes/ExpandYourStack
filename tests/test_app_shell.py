from fastapi.testclient import TestClient

from app.core.database import get_database_readiness
from app.main import app, create_app


def test_dashboard_shows_branded_empty_state() -> None:
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert "Expand Your Stack" in response.text
    assert "<nav" not in response.text
    assert (
        "Your workspace is being set up. Profile and learning-path tools will appear here as they’re added."
        in response.text
    )


def test_health_reports_ready_when_database_is_reachable(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "test.db")
    client = TestClient(test_app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ready"}


def test_health_reports_unavailable_when_database_check_fails(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "test.db")
    test_app.dependency_overrides[get_database_readiness] = lambda: False
    client = TestClient(test_app)

    response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "unavailable",
    }


def test_dashboard_assets_are_served_locally() -> None:
    client = TestClient(app)

    page = client.get("/")
    stylesheet = client.get("/static/css/styles.css")
    htmx_script = client.get("/static/vendor/htmx.min.js")

    assert "/static/css/styles.css" in page.text
    assert "/static/vendor/htmx.min.js" in page.text
    assert stylesheet.status_code == 200
    assert htmx_script.status_code == 200


def test_database_path_is_independent_of_current_working_directory(
    tmp_path, monkeypatch
) -> None:
    database_path = tmp_path / "project-root" / "instance" / "test.db"
    working_directory = tmp_path / "other-working-directory"
    working_directory.mkdir()
    monkeypatch.chdir(working_directory)
    client = TestClient(create_app(database_path=database_path))

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ready"}
