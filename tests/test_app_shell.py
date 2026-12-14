from fastapi.testclient import TestClient

from app.main import create_app


def test_dashboard_shows_branded_profile_shell(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "dashboard.db")

    with TestClient(test_app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Expand Your Stack" in response.text
    assert "<nav" not in response.text
    assert "Your profile" in response.text


def test_dashboard_assets_are_served_locally(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "assets.db")
    with TestClient(test_app) as client:
        page = client.get("/")
        stylesheet = client.get("/static/css/styles.css")
        htmx_script = client.get("/static/vendor/htmx.min.js")

    assert "/static/css/styles.css" in page.text
    assert "/static/vendor/htmx.min.js" in page.text
    assert stylesheet.status_code == 200
    assert htmx_script.status_code == 200
