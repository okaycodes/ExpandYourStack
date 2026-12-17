import re

from fastapi.testclient import TestClient

from app.main import create_app


def test_direct_navigation_keeps_the_editor_on_my_profile(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "dashboard.db")) as client:
        dashboard = client.get("/")
        profile = client.get("/profile")

    for response, current in [(dashboard, "/"), (profile, "/profile")]:
        assert response.status_code == 200
        assert response.text.lower().count("<!doctype html>") == 1
        assert "ExpandStack" in response.text
        assert "Expand your capabilities" in response.text
        assert '<nav' in response.text
        assert 'href="/profile"' in response.text
        assert 'href="/"' in response.text
        assert f'href="{current}" aria-current="page"' in response.text
        assert response.text.count('aria-current="page"') == 1
    assert "Build a task-tracker REST API with Python/FastAPI" in dashboard.text

    assert "My Skill Profile" in profile.text
    assert "Save profile" not in dashboard.text
    assert 'id="learning-path"' in dashboard.text
    assert 'id="goal-requirements"' in dashboard.text


def test_workspace_assets_are_served_locally(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "assets.db")
    with TestClient(test_app) as client:
        stylesheets = [
            "/static/css/base.css",
            "/static/css/components.css",
            "/static/css/layout.css",
            "/static/dashboard/css/dashboard.css",
            "/static/skill_profile/css/profile.css",
            "/static/gap_analysis/css/gap-analysis.css",
            "/static/progress/css/progress.css",
            "/static/agent/css/coach.css",
            "/static/goals/css/goals.css",
        ]
        for url in ("/", "/profile", "/ai-learning-coach", "/goals"):
            page = client.get(url)
            assert re.findall(r'href="([^"]+\.css)"', page.text) == stylesheets
            assert "/static/vendor/htmx.min.js" in page.text
        for url in stylesheets:
            response = client.get(url)
            assert response.status_code == 200
            assert response.headers["content-type"].startswith("text/css")
            assert response.text.strip()
        assert client.get("/static/waves.svg").status_code == 200
        assert client.get("/static/dashboard/router.py").status_code == 404
        htmx_script = client.get("/static/vendor/htmx.min.js")

    assert htmx_script.status_code == 200


def test_htmx_navigation_and_panel_updates_reuse_the_shell_styles(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "styles.db")) as client:
        for url, target in [
            ("/", "workspace"),
            ("/profile", "workspace"),
            ("/profile", "profile"),
            ("/dashboard/overview", "goal-overview"),
            ("/goal/requirements", "goal-requirements"),
            ("/progress/path", "learning-path"),
            ("/ai-learning-coach", "workspace"),
            ("/ai-learning-coach", "coach-preview"),
        ]:
            response = client.get(url, headers={"HX-Request": "true", "HX-Target": target})
            assert response.status_code == 200
            assert not response.history
            assert 'rel="stylesheet"' not in response.text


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
