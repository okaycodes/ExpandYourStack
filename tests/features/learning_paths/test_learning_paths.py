from fastapi.testclient import TestClient

from app.main import create_app
from tests.helpers import LearningPathParser


def test_full_view_shows_prerequisite_first_learning_path_in_phase_order(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        response = client.get("/learning-path")

    parser = LearningPathParser()
    parser.feed(response.text)

    assert response.status_code == 200
    assert parser.steps == [
        ("Python", "Active"),
        ("API", "Pending"),
        ("REST API", "Pending"),
        ("FastAPI", "Pending"),
        ("SQL", "Pending"),
        ("SQLite", "Pending"),
        ("QA", "Pending"),
        ("Automation Testing", "Pending"),
        ("Docker", "Pending"),
    ]


def test_unclassified_requirements_follow_mapped_skills_in_alphabetical_order(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        client.post("/goal/skills", data={"skill_id": "56", "q": ""})
        client.post("/goal/skills", data={"skill_id": "90", "q": ""})
        response = client.get("/learning-path")

    parser = LearningPathParser()
    parser.feed(response.text)

    assert response.status_code == 200
    assert parser.steps[-2:] == [("C++", "Pending"), ("Java", "Pending")]


def test_learning_path_opens_directly_and_through_workspace_navigation(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        assert 'href="/learning-path"' in client.get("/profile").text
        page = client.get("/learning-path")
        workspace = client.get(
            "/learning-path", headers={"HX-Request": "true", "HX-Target": "workspace"}
        )
        restored = client.get(
            "/learning-path",
            headers={"HX-Request": "true", "HX-History-Restore-Request": "true"},
        )
        assert "<html" in restored.text
        assert path_steps(restored) == path_steps(page)
        direct_fragment = client.get("/progress/path", follow_redirects=False)
        assert direct_fragment.status_code == 303
        assert direct_fragment.headers["location"] == "/learning-path"
        assert "<html" in page.text
        assert "<html" not in workspace.text
        for response in (page, workspace):
            assert 'href="/learning-path" aria-current="page"' in response.text
            assert response.text.count('<main id="workspace">') == 1
            assert "Docker" in response.text


def path_steps(response):
    parser = LearningPathParser()
    parser.feed(response.text)
    return parser.steps


def test_dashboard_preview_follows_active_step_with_full_path_totals(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        page = client.get("/")
        assert "View full learning path" in page.text
        assert path_steps(page) == [
            ("Python", "Active"), ("API", "Pending"), ("REST API", "Pending"),
            ("FastAPI", "Pending"), ("SQL", "Pending"),
        ]
        for skill in (75, 221, 377, 430):
            client.post(f"/progress/{skill}")
        preview = client.get("/progress/path", headers={"HX-Request": "true"})
        assert path_steps(preview) == [
            ("REST API", "Completed"), ("FastAPI", "Completed"), ("SQL", "Active"),
            ("SQLite", "Pending"), ("QA", "Pending"),
        ]
        assert "4 / 9 completed" in preview.text
        assert "4 / 9 completed" in client.get("/learning-path").text
        for skill in (92, 277, 386, 414):
            client.post(f"/progress/{skill}")
        assert path_steps(client.get("/")) == [
            ("QA", "Completed"), ("Automation Testing", "Completed"), ("Docker", "Active"),
        ]


def test_completion_returns_the_originating_path_and_announces_progress(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        headers = {"HX-Request": "true", "HX-Target": "learning-path"}
        full = client.get("/learning-path")
        assert 'action="/progress/13"' in full.text
        assert 'name="full_path" value="true"' in full.text
        result = client.post("/progress/13", data={"full_path": "true"}, headers=headers)
        assert result.headers["HX-Trigger-After-Swap"] == "progressChanged"
        assert "<main" not in result.text
        assert len(path_steps(result)) == 9
        assert path_steps(result)[-1] == ("Docker", "Completed")
        assert 'action="/progress/13"' not in result.text
        assert "Docker marked complete." in result.text
        preview = client.post("/progress/75", headers=headers)
        assert len(path_steps(preview)) == 5
        assert path_steps(preview)[1] == ("API", "Active")
        assert "2 / 9 completed" in preview.text
        assert 'hx-post="/progress/221"' in preview.text
        redirected = client.post("/progress/221", data={"full_path": "true"})
        assert redirected.history[0].status_code == 303
        assert redirected.url.path == "/learning-path"
        assert "3 / 9 completed" in redirected.text


def test_full_path_progress_tracks_out_of_order_steps_and_profile_removal(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        client.post("/progress/13")
        page = client.get("/learning-path")
        assert "Next recommended skill" in page.text
        assert "1 / 9 completed" in page.text
        assert path_steps(page)[0] == ("Python", "Active")
        client.post("/progress/75")
        client.delete("/profile/skills/75")
        panel = client.get(
            "/learning-path", headers={"HX-Request": "true", "HX-Target": "learning-path"}
        )
        assert "<main" not in panel.text
        assert path_steps(panel) == path_steps(page)
