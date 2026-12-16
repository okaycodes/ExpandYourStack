from fastapi.testclient import TestClient

from app.main import create_app
from tests.features.gap_analysis.test_gap_analysis import GoalRequirementParser

GAP = "/skill-gap-analysis"
PANEL = {"HX-Request": "true", "HX-Target": "goal-requirements"}


def requirements(response):
    parser = GoalRequirementParser()
    parser.feed(response.text)
    return parser.requirements


def test_expand_and_navigate_to_skill_gap_analysis(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "gap.db")) as client:
        dashboard = client.get("/")
        assert dashboard.text.count(f'href="{GAP}"') == 2
        page = client.get(GAP)
        workspace = client.get(GAP, headers={"HX-Request": "true", "HX-Target": "workspace"})
        restored = client.get(
            GAP, headers={"HX-Request": "true", "HX-History-Restore-Request": "true"}
        )
        assert "<html" in restored.text
        assert requirements(restored) == requirements(page)
        assert "<html" in page.text
        assert "<html" not in workspace.text
        for response in (page, workspace):
            assert response.text.count('<main id="workspace">') == 1
            assert f'href="{GAP}" aria-current="page"' in response.text
            assert requirements(response) == requirements(dashboard)
            assert 'id="learning-path"' not in response.text
            assert "Build a task-tracker REST API with Python/FastAPI" in response.text


def test_search_in_the_expanded_view_with_and_without_htmx(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "gap.db")) as client:
        page = client.get(GAP, params={"q": "sql"})
        assert f'action="{GAP}"' in page.text
        assert "PostgreSQL" in page.text
        assert page.text.count(">Selected<") == 2
        panel = client.get(GAP, params={"q": "C++"}, headers=PANEL)
        assert "C++" in panel.text
        assert "<main" not in panel.text
        assert "Expand Skill Gap Analysis" not in panel.text
        assert "No matching skills." in client.get(GAP, params={"q": "zzznotreal"}).text


def test_expanded_edits_preserve_search_and_shared_prerequisites_after_restart(tmp_path):
    db = tmp_path / "gap.db"
    form = {"expanded": "true", "q": "sql"}
    with TestClient(create_app(database_path=db)) as client:
        added = client.post("/goal/skills", data={**form, "skill_id": 14})
        assert added.history[0].status_code == 303
        assert added.url.path == GAP
        assert added.url.params["q"] == "sql"
        assert "Goal skill added." in added.text
        assert added.text.count(">Selected<") == 3
        removed = client.post("/goal/skills/92", data=form, headers=PANEL)
        assert removed.headers["HX-Trigger-After-Swap"] == "goalRequirementsChanged"
        assert "<main" not in removed.text
        assert "Goal skill removed." in removed.text
        assert removed.text.count(">Selected<") == 2
        assert removed.text.count("<h3>SQL</h3>") == 1
        assert requirements(removed)["SQL"]["kind"] == "Prerequisite"
        assert requirements(removed)["PostgreSQL"]["kind"] == "Goal skill"
        assert requirements(removed)["SQLite"]["kind"] == "Goal skill"

    with TestClient(create_app(database_path=db)) as client:
        assert requirements(client.get(GAP)) == requirements(removed)
        cleared = client.post("/goal/skills/14", data=form)
        assert cleared.url.path == GAP
        assert requirements(cleared)["SQL"]["kind"] == "Prerequisite"


def test_expanded_completion_refreshes_requirements_and_preserves_held_skill(tmp_path):
    db = tmp_path / "gap.db"
    form = {"expanded": "true", "q": "docker"}
    with TestClient(create_app(database_path=db)) as client:
        page = client.get(GAP, params={"q": "docker"})
        assert 'hx-target="#learning-path"' not in page.text
        assert 'name="expanded" value="true"' in page.text
        completed = client.post(
            "/progress/13", data=form, headers={"HX-Request": "true", "HX-Target": "gap-feedback"}
        )
        assert completed.headers["HX-Trigger-After-Swap"] == "progressChanged"
        assert 'id="learning-path"' not in completed.text
        panel = client.get(GAP, params={"q": "docker", "notice": "completed"}, headers=PANEL)
        assert "Skill marked complete." in panel.text
        assert requirements(panel)["Docker"]["status"] == "Held"
        assert requirements(panel)["Python"]["status"] == "Missing"
        removed = client.post("/goal/skills/13", data=form)
        assert "Docker" not in requirements(removed)
        stale = client.post("/progress/13", data=form, headers={"Accept": "text/html"})
        assert stale.url.path == GAP
        assert stale.url.params["q"] == "docker"
        assert "This skill is no longer required" in stale.text
        assert "Skill marked complete." not in stale.text
        assert "Docker" in client.get("/profile").text
        restored = client.post("/goal/skills", data={**form, "skill_id": 13}, headers=PANEL)
        assert requirements(restored)["Docker"]["status"] == "Held"
        regular = client.post("/progress/430", data={**form, "q": "api"})
        assert regular.url.path == GAP
        assert regular.url.params["q"] == "api"
        assert requirements(regular)["FastAPI"]["status"] == "Held"

    with TestClient(create_app(database_path=db)) as client:
        assert "2 / 9 completed" in client.get("/learning-path").text
        assert requirements(client.get(GAP))["Docker"]["status"] == "Held"


def test_empty_requirements_keep_search_and_allow_recovery(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "gap.db")) as client:
        for skill_id in (75, 221, 377, 430, 92, 277, 13, 414):
            empty = client.post(f"/goal/skills/{skill_id}", data={"expanded": "true"})
        assert not requirements(empty)
        assert "No goal requirements" in empty.text
        assert 'id="goal-skill-search"' in empty.text
        invalid = client.post(
            "/goal/skills",
            data={"expanded": "true", "skill_id": 999999, "q": "C++"},
            headers={"Accept": "text/html"},
        )
        assert invalid.url.path == GAP
        assert "Choose a skill from the catalog" in invalid.text
        assert "C++" in invalid.text
        assert not requirements(invalid)
        added = client.post("/goal/skills", data={"expanded": "true", "skill_id": 13})
        assert set(requirements(added)) == {"Docker"}
