from fastapi.testclient import TestClient

from app.core.database import get_database_readiness
from app.main import create_app


def test_health_reports_ready_when_database_is_reachable(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "test.db")
    with TestClient(test_app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ready"}


def test_health_reports_unavailable_when_database_check_fails(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "test.db")
    test_app.dependency_overrides[get_database_readiness] = lambda: False
    with TestClient(test_app) as client:
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {
        "status": "unavailable",
        "database": "unavailable",
    }


def test_database_path_is_independent_of_current_working_directory(
    tmp_path, monkeypatch
) -> None:
    database_path = tmp_path / "project-root" / "instance" / "test.db"
    working_directory = tmp_path / "other-working-directory"
    working_directory.mkdir()
    monkeypatch.chdir(working_directory)
    with TestClient(create_app(database_path=database_path)) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ready"}
