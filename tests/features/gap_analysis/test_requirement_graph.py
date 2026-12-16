import re

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.features.gap_analysis.test_gap_page import GAP, requirements
from tests.helpers import LearningPathParser


@pytest.mark.parametrize("page", ["/", GAP])
def test_graph_exposes_each_skill_once_with_only_catalog_edges(tmp_path, page):
    with TestClient(create_app(database_path=tmp_path / "graph.db")) as client:
        response = client.get(page)
        assert 'aria-label="Skill prerequisite graph"' in response.text
        assert sorted(re.findall(r'aria-label="Inspect ([^"]+)"', response.text)) == [
            "API", "Automation Testing", "Docker", "FastAPI", "Python",
            "QA", "REST API", "SQL", "SQLite",
        ]
        assert {
            (parent.removeprefix("Prerequisite: "), child)
            for child, item in requirements(response).items()
            for parent in item["prerequisites"]
        } == {
            ("API", "REST API"),
            ("Python", "FastAPI"),
            ("SQL", "SQLite"),
            ("QA", "Automation Testing"),
        }
        assert requirements(response)["QA"]["kind"] == "Prerequisite"
        assert requirements(response)["Docker"]["kind"] == "Goal skill"


@pytest.mark.parametrize("page,fragment", [("/", "/goal/requirements"), (GAP, GAP)])
def test_inspecting_docker_is_temporary_and_leaves_rest_api_active(tmp_path, page, fragment):
    with TestClient(create_app(database_path=tmp_path / "graph.db")) as client:
        client.post("/progress/75")
        client.post("/progress/221")
        profile = client.get("/profile").text
        path = client.get("/learning-path").text
        before = client.get(page)
        assert 'aria-label="Selected skill: REST API"' in before.text
        assert f'hx-get="{fragment}?selected=13"' in before.text
        selected = client.get(
            fragment, params={"selected": 13},
            headers={"HX-Request": "true", "HX-Target": "requirement-graph"},
        )
        assert "<main" not in selected.text
        assert "HX-Trigger-After-Swap" not in selected.headers
        assert 'aria-label="Selected skill: Docker"' in selected.text
        assert "No prerequisite" in selected.text
        assert "No dependent skills" in selected.text
        assert requirements(selected) == requirements(before)
        assert client.get("/profile").text == profile
        assert client.get("/learning-path").text == path
        assert 'aria-label="Selected skill: REST API"' in client.get(page).text


@pytest.mark.parametrize("page,target", [("/", "learning-path"), (GAP, "gap-feedback")])
def test_complete_pending_node_and_reinspect_after_progress(tmp_path, page, target):
    with TestClient(create_app(database_path=tmp_path / "graph.db")) as client:
        inspected = client.get(page, params={"selected": 13, "q": "dock"})
        assert 'aria-label="Selected skill: Docker"' in inspected.text
        assert 'action="/progress/13"' in inspected.text
        assert f'hx-target="#{target}"' in inspected.text
        data = {"expanded": "true", "q": "dock"} if page == GAP else {}
        result = client.post(
            "/progress/13", data=data,
            headers={"HX-Request": "true", "HX-Target": target},
        )
        assert result.headers["HX-Trigger-After-Swap"] == "progressChanged"
        current = client.get(page, params={"selected": 13, "q": "dock"})
        assert "Held · Direct goal skill" in current.text
        assert 'action="/progress/13"' not in current.text
        assert 'action="/goal/skills/13"' in current.text
        if page == GAP:
            assert 'value="dock"' in current.text
        path = LearningPathParser()
        path.feed(client.get("/learning-path").text)
        assert dict(path.steps)["Docker"] == "Completed"
        assert dict(path.steps)["Python"] == "Active"
        assert "1 of 9 skills (11%)" in client.get("/").text


def test_shared_sql_parent_is_inspectable_when_held_and_derived(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "graph.db")) as client:
        client.post("/goal/skills", data={"skill_id": 14})
        client.post("/progress/92")
        client.post("/goal/skills/92")
        graph = client.get(GAP, params={"selected": 92})
        assert graph.text.count('aria-label="Inspect SQL"') == 1
        assert "Held · Derived prerequisite" in graph.text
        assert "PostgreSQL, SQLite" in graph.text
        assert 'action="/goal/skills/92"' not in graph.text
        for name in ("PostgreSQL", "SQLite"):
            assert requirements(graph)[name]["prerequisites"] == ["Prerequisite: SQL"]
        assert 'aria-label="Selected skill: Python"' in client.get(GAP, params={"selected": 33}).text


def test_graph_terminal_states_have_no_automatic_selection(tmp_path):
    with TestClient(create_app(database_path=tmp_path / "graph.db")) as client:
        for skill_id in (75, 221, 377, 430, 92, 277, 414):
            client.delete(f"/goal/skills/{skill_id}")
        client.post("/progress/13")
        for page in ("/", GAP):
            complete = client.get(page)
            assert "All goal skills held" in complete.text
            assert 'aria-label="Selected skill:' not in complete.text
            assert 'aria-label="Inspect Docker"' in complete.text
        client.post("/goal/skills/13")
        for page in ("/", GAP):
            empty = client.get(page)
            assert "No goal requirements" in empty.text
            assert 'aria-label="Selected skill:' not in empty.text
            assert 'id="goal-skill-search"' in empty.text
