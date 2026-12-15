from fastapi.testclient import TestClient

from app.main import create_app


def test_direct_navigation_keeps_the_editor_on_my_profile(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "dashboard.db")) as client:
        dashboard = client.get("/")
        profile = client.get("/profile")

    for response, current in [(dashboard, "/"), (profile, "/profile")]:
        assert response.status_code == 200
        assert response.text.count("<!doctype html>") == 1
        assert "BeyondStack" in response.text
        assert "Expand your capabilities" in response.text
        assert '<nav' in response.text
        assert 'href="/profile"' in response.text
        assert 'href="/"' in response.text
        assert f'href="{current}" aria-current="page"' in response.text
        assert response.text.count('aria-current="page"') == 1
        assert "Build a task-tracker REST API with Python/FastAPI" in response.text

    assert "Save profile" in profile.text
    assert "Save profile" not in dashboard.text
    assert 'id="learning-path"' in dashboard.text
    assert 'id="goal-requirements"' in dashboard.text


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


def test_htmx_navigation_updates_content_and_current_link_without_shell(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "dashboard.db")) as client:
        for path, heading in [("/profile", "My Profile"), ("/", "Build your next skill set.")]:
            response = client.get(path, headers={"HX-Request": "true", "HX-Target": "workspace"})
            assert response.status_code == 200
            assert "<html" not in response.text
            assert "<aside" not in response.text
            assert response.text.count('<main id="workspace"') == 1
            assert heading in response.text
            assert f'href="{path}" aria-current="page"' in response.text

        panel = client.get("/profile", headers={"HX-Request": "true", "HX-Target": "profile"})
        assert 'id="profile"' in panel.text
        assert "<main" not in panel.text
        assert "<nav" not in panel.text
