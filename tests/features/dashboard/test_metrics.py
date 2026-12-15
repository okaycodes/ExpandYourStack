import re

from fastapi.testclient import TestClient

from app.main import create_app


def assert_metrics(html: str, current: int, remaining: int, count: str, percent: int):
    text = " ".join(re.sub(r"<[^>]+>", " ", html).split())
    assert f"Current skills {current}" in text
    assert f"Skills to learn {remaining}" in text
    assert f"Goal progress {percent}%" in text
    unit = "skill" if count.endswith(" of 1") else "skills"
    assert f"{count} {unit} ({percent}%)" in text
    assert re.search(rf'<progress\b[^>]*value="{percent}"', html)


def test_fresh_dashboard_counts_all_requirements_including_qa(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        page = client.get("/")
    assert page.status_code == 200
    assert_metrics(page.text, 3, 9, "0 of 9", 0)


def test_direct_overview_visit_redirects_to_the_full_dashboard(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        page = client.get("/dashboard/overview")

    assert [redirect.status_code for redirect in page.history] == [303]
    assert page.url.path == "/"
    assert page.status_code == 200
    assert "<!doctype html>" in page.text.lower()
    assert 'id="learning-path"' in page.text
    assert_metrics(page.text, 3, 9, "0 of 9", 0)


def test_completed_steps_refresh_the_overview_without_a_page_reload(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        headers = {"HX-Request": "true"}
        for skill in (75, 221):
            saved = client.post(f"/progress/{skill}", headers=headers)
            assert saved.headers["HX-Trigger-After-Swap"] == "progressChanged"
        overview = client.get("/dashboard/overview", headers=headers)
        page = client.get("/")

    assert overview.status_code == 200
    assert not overview.history
    assert "<main" not in overview.text
    assert 'hx-get="/dashboard/overview"' in page.text
    for event in ("profileChanged", "goalRequirementsChanged", "progressChanged"):
        assert f"{event} from:body" in page.text
    assert_metrics(overview.text, 5, 7, "2 of 9", 22)
    assert_metrics(page.text, 5, 7, "2 of 9", 22)


def test_requirement_edits_keep_held_skills_and_distinguish_empty_from_complete(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        def overview():
            return client.get("/dashboard/overview", headers={"HX-Request": "true"}).text

        client.post("/progress/75")
        client.delete("/goal/skills/13")
        assert_metrics(overview(), 4, 7, "1 of 8", 13)

        for skill in (221, 377, 430, 92, 277, 414):
            assert client.delete(f"/goal/skills/{skill}").status_code == 200
        assert_metrics(overview(), 4, 0, "1 of 1", 100)

        client.delete("/goal/skills/75")
        empty = overview()
        assert_metrics(empty, 4, 0, "0 of 0", 0)
        assert 'href="#goal-skill-search"' in empty

        client.post("/goal/skills", data={"skill_id": "414"})
        assert_metrics(overview(), 4, 2, "0 of 2", 0)


def test_dashboard_provides_update_feedback_and_recovery(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        page = client.get("/")
    assert "Updating dashboard" in page.text
    assert "Could not confirm the latest changes" in page.text
    assert 'href="/">Reload dashboard</a>' in page.text
