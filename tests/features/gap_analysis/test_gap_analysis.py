import json
from html.parser import HTMLParser
from pathlib import Path

from fastapi.testclient import TestClient
import pytest

from app.core.database import create_database_engine, create_session_factory
from app.core.migrations import upgrade_database
from app.features.skill_catalog import Skill
from app.features.skill_profile.models import LearnerProfile
from app.main import create_app


class GoalRequirementParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.requirements: dict[str, dict[str, str | list[str]]] = {}
        self._current_requirement: dict[str, str | list[str]] | None = None
        self._capturing: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        if tag == "article" and "goal-requirement" in classes:
            self._current_requirement = {
                "name": "",
                "status": "",
                "kind": "",
                "prerequisites": [],
            }
        elif self._current_requirement is not None and tag == "h3":
            self._capturing = "name"
        elif self._current_requirement is not None and "requirement-status" in classes:
            self._capturing = "status"
        elif self._current_requirement is not None and "requirement-kind" in classes:
            self._capturing = "kind"
        elif (
            self._current_requirement is not None
            and "requirement-prerequisite" in classes
        ):
            self._capturing = "prerequisites"

    def handle_data(self, data: str) -> None:
        if self._current_requirement is None or self._capturing is None:
            return
        value = self._current_requirement[self._capturing]
        if isinstance(value, list):
            value.append(data)
        else:
            self._current_requirement[self._capturing] = value + data

    def handle_endtag(self, tag: str) -> None:
        if tag in {"h3", "span", "p"}:
            self._capturing = None
        elif tag == "article" and self._current_requirement is not None:
            name = str(self._current_requirement["name"]).strip()
            self.requirements[name] = self._current_requirement
            self._current_requirement = None


class LearningPathParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.steps: list[tuple[str, str]] = []
        self._in_path = False
        self._current_step: dict[str, str] | None = None
        self._capturing: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        if tag == "section" and attributes.get("id") == "learning-path":
            self._in_path = True
        elif self._in_path and tag == "li" and "learning-path-step" in classes:
            self._current_step = {"name": "", "status": ""}
        elif self._current_step is not None and tag == "h3":
            self._capturing = "name"
        elif self._current_step is not None and "step-status" in classes:
            self._capturing = "status"

    def handle_data(self, data: str) -> None:
        if self._current_step is not None and self._capturing is not None:
            self._current_step[self._capturing] += data

    def handle_endtag(self, tag: str) -> None:
        if tag in {"h3", "span"}:
            self._capturing = None
        elif tag == "li" and self._current_step is not None:
            self.steps.append(
                (
                    self._current_step["name"].strip(),
                    self._current_step["status"].strip(),
                )
            )
            self._current_step = None
        elif tag == "section" and self._in_path:
            self._in_path = False


class FakeGoalSkillSuggestionProvider:
    def __init__(self, result: object) -> None:
        self.result = result
        self.calls: list[tuple[str, tuple[tuple[int, str], ...]]] = []

    def suggest_goal_skill_ids(
        self, goal: str, catalog: tuple[Skill, ...]
    ) -> object:
        self.calls.append((goal, tuple((skill.id, skill.name) for skill in catalog)))
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class ProfileSkillCardParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.cards: list[tuple[str, str, str]] = []
        self._current_card: dict[str, list[str] | str] | None = None
        self._capturing: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        if tag == "article" and "skill-card" in classes:
            self._current_card = {"name": [], "proficiency": [], "years": ""}
        elif self._current_card is not None and tag == "h3":
            self._capturing = "name"
        elif (
            self._current_card is not None
            and tag == "option"
            and "selected" in attributes
        ):
            self._capturing = "proficiency"
        elif (
            self._current_card is not None
            and tag == "input"
            and attributes.get("name") == "years_experience"
        ):
            self._current_card["years"] = attributes.get("value") or ""

    def handle_data(self, data: str) -> None:
        if self._current_card is not None and self._capturing is not None:
            value = self._current_card[self._capturing]
            assert isinstance(value, list)
            value.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"h3", "option"}:
            self._capturing = None
        elif tag == "article" and self._current_card is not None:
            name = " ".join(self._current_card["name"])
            proficiency = " ".join(self._current_card["proficiency"])
            years = self._current_card["years"]
            assert isinstance(years, str)
            self.cards.append((name, proficiency, years))
            self._current_card = None


def test_dashboard_shows_seeded_goal_requirement_graph_and_missing_skills(
    tmp_path,
) -> None:
    provider = FakeGoalSkillSuggestionProvider([33])
    test_app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )

    with TestClient(test_app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Goal requirements" in response.text

    parser = GoalRequirementParser()
    parser.feed(response.text)

    assert set(parser.requirements) == {
        "Python",
        "API",
        "REST API",
        "FastAPI",
        "SQL",
        "SQLite",
        "Docker",
        "Automation Testing",
        "QA",
    }
    assert parser.requirements["Automation Testing"]["kind"] == "Goal skill"
    assert parser.requirements["QA"]["kind"] == "Prerequisite"
    assert provider.calls == []
    assert all(
        requirement["status"] == "Missing"
        for requirement in parser.requirements.values()
    )
    assert all(
        requirement["kind"] == "Goal skill"
        for name, requirement in parser.requirements.items()
        if name != "QA"
    )
    assert parser.requirements["REST API"]["prerequisites"] == [
        "Prerequisite: API"
    ]
    assert parser.requirements["FastAPI"]["prerequisites"] == [
        "Prerequisite: Python"
    ]
    assert parser.requirements["SQLite"]["prerequisites"] == [
        "Prerequisite: SQL"
    ]


def test_dashboard_shows_prerequisite_first_learning_path_in_phase_order(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        response = client.get("/")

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


def test_completing_out_of_order_updates_only_the_held_path_step(tmp_path) -> None:
    with TestClient(
        create_app(database_path=tmp_path / "learner.db"), follow_redirects=False
    ) as client:
        completed = client.post("/progress/13")
        first_response = client.get("/")
        next_completed = client.post("/progress/75")
        response = client.get("/")

    parser = LearningPathParser()
    parser.feed(response.text)
    steps = dict(parser.steps)
    first_parser = LearningPathParser()
    first_parser.feed(first_response.text)
    first_steps = dict(first_parser.steps)

    assert completed.status_code == 303
    assert next_completed.status_code == 303
    assert first_steps["Python"] == "Active"
    assert steps["Docker"] == "Completed"
    assert steps["Python"] == "Completed"
    assert steps["API"] == "Active"


def test_learning_path_statuses_rederive_from_profile_after_restart(tmp_path) -> None:
    database_path = tmp_path / "learner.db"
    with TestClient(
        create_app(database_path=database_path), follow_redirects=False
    ) as client:
        completed = client.post("/progress/13")

    with TestClient(create_app(database_path=database_path)) as restarted_client:
        response = restarted_client.get("/")

    parser = LearningPathParser()
    parser.feed(response.text)

    assert completed.status_code == 303
    assert response.status_code == 200
    assert dict(parser.steps)["Docker"] == "Completed"
    assert dict(parser.steps)["Python"] == "Active"


def test_path_shows_all_complete_when_every_requirement_is_held(tmp_path) -> None:
    requirement_ids = (75, 221, 377, 430, 92, 277, 386, 414, 13)
    with TestClient(
        create_app(database_path=tmp_path / "learner.db"), follow_redirects=False
    ) as client:
        for skill_id in requirement_ids:
            response = client.post(f"/progress/{skill_id}")
            assert response.status_code == 303
        dashboard = client.get("/")

    parser = LearningPathParser()
    parser.feed(dashboard.text)

    assert dashboard.status_code == 200
    assert "All requirements complete." in dashboard.text
    assert parser.steps
    assert all(status == "Completed" for _, status in parser.steps)


def test_path_empty_state_links_to_requirement_skill_search(tmp_path) -> None:
    goal_skill_ids = (75, 221, 377, 430, 92, 277, 13, 414)
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        for skill_id in goal_skill_ids:
            removed = client.request("DELETE", f"/goal/skills/{skill_id}", data={"q": ""})
            assert removed.status_code == 200
        response = client.get("/")

    parser = LearningPathParser()
    parser.feed(response.text)

    assert response.status_code == 200
    assert parser.steps == []
    assert "No goal requirements are selected yet." in response.text
    assert 'href="#goal-skill-search"' in response.text


def test_dashboard_panels_are_available_from_their_own_routes(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        profile = client.get("/profile")
        requirements = client.get("/goal/requirements")
        progress = client.get("/progress/path")

    assert profile.status_code == 200
    assert 'id="profile"' in profile.text
    assert 'id="goal-requirements"' not in profile.text
    assert 'id="learning-path"' not in profile.text
    assert requirements.status_code == 200
    assert 'id="goal-requirements"' in requirements.text
    assert 'id="profile"' not in requirements.text
    assert 'id="learning-path"' not in requirements.text
    assert progress.status_code == 200
    assert 'id="learning-path"' in progress.text
    assert 'id="profile"' not in progress.text
    assert 'id="goal-requirements"' not in progress.text


def test_dashboard_panels_refetch_on_their_sibling_update_events(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        response = client.get("/")

    assert 'hx-get="/profile"' in response.text
    assert 'hx-trigger="progressChanged from:body"' in response.text
    assert 'hx-get="/goal/requirements"' in response.text
    assert 'profileChanged from:body, progressChanged from:body' in response.text
    assert "event.detail?.requirementNotice" in response.text
    assert 'hx-get="/progress/path"' in response.text
    assert 'profileChanged from:body, goalRequirementsChanged from:body' in response.text


def test_profile_htmx_update_returns_its_fragment_and_notifies_siblings(
    tmp_path,
) -> None:
    profile_data = {
        "goal": "Build a Node.js service",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
    }
    with TestClient(
        create_app(
            database_path=tmp_path / "learner.db",
            goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]),
        )
    ) as client:
        response = client.put(
            "/profile", data=profile_data, headers={"HX-Request": "true"}
        )
        requirements = client.get("/goal/requirements")
        progress = client.get("/progress/path")

    assert response.status_code == 200
    assert response.headers["HX-Trigger-After-Swap"] == "profileChanged"
    assert 'id="profile"' in response.text
    assert 'id="goal-requirements"' not in response.text
    assert 'id="learning-path"' not in response.text
    assert "Node.js" in requirements.text
    assert "Node.js" in progress.text


def test_htmx_goal_change_fallback_notice_reaches_requirement_fragment(
    tmp_path,
) -> None:
    profile_data = {
        "goal": "Become a more thoughtful collaborator",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
    }
    with TestClient(
        create_app(
            database_path=tmp_path / "learner.db",
            goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider(
                RuntimeError("provider unavailable")
            ),
        )
    ) as client:
        updated = client.put(
            "/profile", data=profile_data, headers={"HX-Request": "true"}
        )
        event = json.loads(updated.headers["HX-Trigger-After-Swap"])
        notice = event["profileChanged"]["requirementNotice"]
        requirements = client.get("/goal/requirements", params={"notice": notice})

    assert "No catalog skills matched this goal" in notice
    assert "No catalog skills matched this goal" in requirements.text


def test_goal_requirement_edit_returns_its_fragment_and_notifies_path(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        response = client.post(
            "/goal/skills",
            data={"skill_id": "56", "q": ""},
            headers={"HX-Request": "true"},
        )
        refreshed_path = client.get("/progress/path")

    assert response.status_code == 200
    assert response.headers["HX-Trigger-After-Swap"] == "goalRequirementsChanged"
    assert 'id="goal-requirements"' in response.text
    assert 'id="profile"' not in response.text
    assert 'id="learning-path"' not in response.text
    assert "Java" in refreshed_path.text


def test_profile_skill_actions_return_profile_fragment_and_notify_siblings(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        added = client.post(
            "/profile/skills",
            data={"skill_id": "33"},
            headers={"HX-Request": "true"},
        )
        removed = client.delete(
            "/profile/skills/33", headers={"HX-Request": "true"}
        )

    for response in (added, removed):
        assert response.status_code == 200
        assert response.headers["HX-Trigger-After-Swap"] == "profileChanged"
        assert 'id="profile"' in response.text
        assert 'id="goal-requirements"' not in response.text
        assert 'id="learning-path"' not in response.text


def test_goal_requirement_removal_notifies_path_fragment(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        removed = client.request(
            "DELETE",
            "/goal/skills/13",
            data={"q": ""},
            headers={"HX-Request": "true"},
        )

    assert removed.status_code == 200
    assert removed.headers["HX-Trigger-After-Swap"] == "goalRequirementsChanged"
    assert 'id="goal-requirements"' in removed.text
    assert 'id="learning-path"' not in removed.text


def test_regular_profile_requirement_and_completion_forms_redirect(tmp_path) -> None:
    profile_data = {
        "goal": "Build a task-tracker REST API with Python/FastAPI",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
    }
    with TestClient(
        create_app(
            database_path=tmp_path / "learner.db",
            goal_skill_suggestion_provider=FakeGoalSkillSuggestionProvider([33]),
        ),
        follow_redirects=False,
    ) as client:
        profile = client.post("/profile", data=profile_data)
        profile_skill = client.post("/profile/skills", data={"skill_id": "33"})
        goal_skill = client.post("/goal/skills", data={"skill_id": "56"})
        removed_goal_skill = client.post("/goal/skills/56", data={"q": ""})
        completion = client.post("/progress/75")

    assert profile.status_code == 303
    assert profile_skill.status_code == 303
    assert goal_skill.status_code == 303
    assert removed_goal_skill.status_code == 303
    assert completion.status_code == 303


def test_unclassified_requirements_follow_mapped_skills_in_alphabetical_order(
    tmp_path,
) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        client.post("/goal/skills", data={"skill_id": "56", "q": ""})
        client.post("/goal/skills", data={"skill_id": "90", "q": ""})
        response = client.get("/")

    parser = LearningPathParser()
    parser.feed(response.text)

    assert response.status_code == 200
    assert parser.steps[-2:] == [("C++", "Pending"), ("Java", "Pending")]


def test_requirement_removal_and_readdition_derive_path_from_profile_state(
    tmp_path,
) -> None:
    with TestClient(
        create_app(database_path=tmp_path / "learner.db"), follow_redirects=False
    ) as client:
        client.post("/progress/13")
        client.request("DELETE", "/goal/skills/13", data={"q": ""})
        without_docker = client.get("/")
        client.post("/goal/skills", data={"skill_id": "13", "q": ""})
        with_docker_again = client.get("/")

    removed_parser = LearningPathParser()
    removed_parser.feed(without_docker.text)
    restored_parser = LearningPathParser()
    restored_parser.feed(with_docker_again.text)

    assert all(name != "Docker" for name, _ in removed_parser.steps)
    assert dict(restored_parser.steps)["Docker"] == "Completed"


def test_profile_skill_addition_and_removal_recalculate_path_statuses(tmp_path) -> None:
    with TestClient(create_app(database_path=tmp_path / "learner.db")) as client:
        added = client.post("/profile/skills", data={"skill_id": "75"})
        with_python = LearningPathParser()
        with_python.feed(added.text)
        removed = client.request("DELETE", "/profile/skills/75")
        without_python = LearningPathParser()
        without_python.feed(removed.text)

    assert added.status_code == 200
    assert dict(with_python.steps)["Python"] == "Completed"
    assert dict(with_python.steps)["API"] == "Active"
    assert removed.status_code == 200
    assert dict(without_python.steps)["Python"] == "Active"
    assert dict(without_python.steps)["API"] == "Pending"


@pytest.mark.parametrize(
    "proficiency", ["Basic", "Intermediate", "Advanced", "Expert"]
)
def test_dashboard_marks_exact_profile_skills_held_at_any_proficiency(
    tmp_path, proficiency: str
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.put(
            "/profile",
            data={
                "goal": "Build a task-tracker REST API with Python/FastAPI",
                "skill_ids": ["430"],
                "proficiency_levels": [proficiency],
                "years_experience": ["0"],
            },
        )

    assert response.status_code == 200
    parser = GoalRequirementParser()
    parser.feed(response.text)

    assert parser.requirements["FastAPI"]["status"] == "Held"
    assert parser.requirements["Python"]["status"] == "Missing"


def test_seeded_goal_requirement_graph_survives_application_restart(tmp_path) -> None:
    database_path = tmp_path / "learner.db"
    with TestClient(create_app(database_path=database_path)) as client:
        first_response = client.get("/")

    with TestClient(create_app(database_path=database_path)) as restarted_client:
        restarted_response = restarted_client.get("/")

    first_parser = GoalRequirementParser()
    first_parser.feed(first_response.text)
    restarted_parser = GoalRequirementParser()
    restarted_parser.feed(restarted_response.text)

    assert first_response.status_code == 200
    assert restarted_response.status_code == 200
    assert first_parser.requirements == restarted_parser.requirements


def test_saved_requirement_removal_is_not_backfilled_on_application_restart(
    tmp_path,
) -> None:
    database_path = tmp_path / "learner.db"
    with TestClient(create_app(database_path=database_path)) as client:
        removed = client.request("DELETE", "/goal/skills/414", data={"q": ""})

    with TestClient(create_app(database_path=database_path)) as restarted_client:
        response = restarted_client.get("/")

    parser = GoalRequirementParser()
    parser.feed(response.text)

    assert removed.status_code == 200
    assert response.status_code == 200
    assert "Automation Testing" not in parser.requirements


def test_gap_analysis_uses_the_profile_identity_exposed_by_skill_profile(
    tmp_path,
) -> None:
    database_path = tmp_path / "learner.db"
    engine = create_database_engine(database_path)
    upgrade_database(engine)
    session_factory = create_session_factory(engine)
    with session_factory() as session:
        session.add(LearnerProfile(id=42, goal="My existing goal"))
        session.commit()
    engine.dispose()

    with TestClient(create_app(database_path=database_path)) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "My existing goal" in response.text
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert set(parser.requirements) == {
        "Python",
        "API",
        "REST API",
        "FastAPI",
        "SQL",
        "SQLite",
        "Docker",
        "Automation Testing",
        "QA",
    }


def test_learner_can_search_the_full_skill_catalog_for_goal_skills(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.get("/skills/search", params={"q": "node"})

    assert response.status_code == 200
    assert "Node.js" in response.text
    assert 'hx-post="/goal/skills"' in response.text


def test_learner_can_add_a_goal_skill_without_adding_it_to_the_profile(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.post("/goal/skills", data={"skill_id": "33", "q": "node"})

    assert response.status_code == 200
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert parser.requirements["Node.js"]["kind"] == "Goal skill"
    assert parser.requirements["Node.js"]["status"] == "Missing"
    assert parser.requirements["JavaScript"]["kind"] == "Prerequisite"
    assert parser.requirements["JavaScript"]["status"] == "Held"


def test_adding_a_skill_outside_the_catalog_returns_not_found(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.post("/goal/skills", data={"skill_id": "999999"})

    assert response.status_code == 404


def test_removing_a_goal_skill_keeps_ancestors_required_by_other_goal_skills(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.request("DELETE", "/goal/skills/75", data={"q": "Python"})

    assert response.status_code == 200
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert parser.requirements["Python"]["kind"] == "Prerequisite"
    assert parser.requirements["FastAPI"]["kind"] == "Goal skill"


def test_goal_skill_edits_persist_after_application_restart(tmp_path) -> None:
    database_path = tmp_path / "learner.db"
    with TestClient(create_app(database_path=database_path)) as client:
        added = client.post("/goal/skills", data={"skill_id": "33", "q": "node"})
        removed = client.request("DELETE", "/goal/skills/75", data={"q": "node"})

    with TestClient(create_app(database_path=database_path)) as restarted_client:
        response = restarted_client.get("/")

    assert added.status_code == 200
    assert removed.status_code == 200
    assert response.status_code == 200
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert parser.requirements["Node.js"]["kind"] == "Goal skill"
    assert parser.requirements["Python"]["kind"] == "Prerequisite"


def test_removing_goal_skill_keeps_held_skill_in_learner_profile(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        added = client.post("/goal/skills", data={"skill_id": "7"})
        removed = client.request("DELETE", "/goal/skills/7", data={"q": ""})
        dashboard = client.get("/")

    assert added.status_code == 200
    assert removed.status_code == 200
    assert dashboard.status_code == 200
    assert 'hx-delete="/profile/skills/7"' in dashboard.text
    parser = GoalRequirementParser()
    parser.feed(dashboard.text)
    assert "JavaScript" not in parser.requirements


def test_learner_can_complete_a_missing_skill_out_of_order_and_remove_it_again(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        before = client.get("/")
        completed = client.post(
            "/progress/430", headers={"HX-Request": "true"}
        )
        profile_after_completion = client.get("/profile")
        requirements_after_completion = client.get("/goal/requirements")
        after_completion = client.get("/")
        removed = client.delete("/profile/skills/430")
        after_removal = client.get("/")

    assert before.status_code == 200
    assert 'hx-post="/progress/430"' in before.text
    assert completed.status_code == 200
    assert completed.headers["HX-Trigger-After-Swap"] == "progressChanged"
    assert "HX-Refresh" not in completed.headers
    assert 'id="learning-path"' in completed.text
    assert 'id="profile"' not in completed.text
    assert 'id="goal-requirements"' not in completed.text
    assert "FastAPI" in profile_after_completion.text
    assert "Held" in requirements_after_completion.text
    assert after_completion.status_code == 200
    requirement_parser = GoalRequirementParser()
    requirement_parser.feed(after_completion.text)
    assert requirement_parser.requirements["FastAPI"]["status"] == "Held"
    assert requirement_parser.requirements["Python"]["status"] == "Missing"
    profile_parser = ProfileSkillCardParser()
    profile_parser.feed(after_completion.text)
    assert ("FastAPI", "Basic", "0") in profile_parser.cards
    assert removed.status_code == 200
    assert after_removal.status_code == 200
    requirement_parser = GoalRequirementParser()
    requirement_parser.feed(after_removal.text)
    assert requirement_parser.requirements["FastAPI"]["status"] == "Missing"


def test_completed_requirement_persists_after_application_restart(tmp_path) -> None:
    database_path = tmp_path / "learner.db"
    with TestClient(create_app(database_path=database_path)) as client:
        completed = client.post(
            "/progress/430", headers={"HX-Request": "true"}
        )

    with TestClient(create_app(database_path=database_path)) as restarted_client:
        response = restarted_client.get("/")

    assert completed.status_code == 200
    assert response.status_code == 200
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert parser.requirements["FastAPI"]["status"] == "Held"
    assert parser.requirements["Python"]["status"] == "Missing"


def test_only_effective_requirements_can_be_completed(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.post("/progress/33")

    assert response.status_code == 422
    assert response.json() == {
        "detail": "Skill 33 is not a requirement for the current goal"
    }


def test_completion_form_works_without_htmx(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.post("/progress/430", follow_redirects=False)

    assert response.status_code == 303
    assert response.headers["location"] == "/"


def test_changed_goal_replaces_requirements_with_agent_suggestion(tmp_path) -> None:
    provider = FakeGoalSkillSuggestionProvider([33])
    test_app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )

    with TestClient(test_app) as client:
        initial = client.get("/")
        assert provider.calls == []
        response = client.put(
            "/profile",
            data={
                "goal": "Build a Node.js service",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )

    assert initial.status_code == 200
    assert response.status_code == 200
    assert len(provider.calls) == 1
    called_goal, catalog = provider.calls[0]
    assert called_goal == "Build a Node.js service"
    assert (33, "Node.js") in catalog
    assert (17, "AWS") in catalog
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert set(parser.requirements) == {"JavaScript", "Node.js"}
    assert parser.requirements["Node.js"]["kind"] == "Goal skill"
    assert parser.requirements["JavaScript"]["kind"] == "Prerequisite"


def test_same_goal_save_and_dashboard_reload_keep_manual_edits_without_agent_call(
    tmp_path,
) -> None:
    provider = FakeGoalSkillSuggestionProvider([33])
    test_app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )

    with TestClient(test_app) as client:
        client.get("/")
        client.post("/goal/skills", data={"skill_id": "33", "q": "node"})
        client.request("DELETE", "/goal/skills/75", data={"q": "node"})
        saved = client.put(
            "/profile",
            data={
                "goal": "Build a task-tracker REST API with Python/FastAPI",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )
        reloaded = client.get("/")

    assert saved.status_code == 200
    assert reloaded.status_code == 200
    assert provider.calls == []
    parser = GoalRequirementParser()
    parser.feed(reloaded.text)
    assert parser.requirements["Node.js"]["kind"] == "Goal skill"
    assert parser.requirements["Python"]["kind"] == "Prerequisite"


def test_manual_requirement_edits_are_replaced_after_a_later_goal_change(
    tmp_path,
) -> None:
    provider = FakeGoalSkillSuggestionProvider([430])
    test_app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )

    with TestClient(test_app) as client:
        client.post("/goal/skills", data={"skill_id": "33", "q": "node"})
        response = client.put(
            "/profile",
            data={
                "goal": "Build an API with FastAPI",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )

    assert response.status_code == 200
    assert len(provider.calls) == 1
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert set(parser.requirements) == {"Python", "FastAPI"}
    assert parser.requirements["FastAPI"]["kind"] == "Goal skill"


@pytest.mark.parametrize(
    "suggestion",
    [[], {"skill_ids": [33]}, "not a list", [430, 999999]],
    ids=["empty", "wrong-shape", "malformed", "unknown-id"],
)
def test_invalid_agent_suggestion_is_rejected_as_a_whole_and_uses_catalog_fallback(
    tmp_path, suggestion: object
) -> None:
    provider = FakeGoalSkillSuggestionProvider(suggestion)
    test_app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )

    with TestClient(test_app) as client:
        response = client.put(
            "/profile",
            data={
                "goal": "Build a Node.js REST API",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )

    assert response.status_code == 200
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert set(parser.requirements) == {
        "JavaScript",
        "Node.js",
        "API",
        "REST API",
    }
    assert "FastAPI" not in parser.requirements


def test_provider_failure_matches_catalog_names_for_another_goal(tmp_path) -> None:
    provider = FakeGoalSkillSuggestionProvider(RuntimeError("provider unavailable"))
    test_app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )

    with TestClient(test_app) as client:
        response = client.put(
            "/profile",
            data={
                "goal": "Learn JavaScript techniques",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )

    assert response.status_code == 200
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert set(parser.requirements) == {"JavaScript"}
    assert parser.requirements["JavaScript"]["kind"] == "Goal skill"
    assert parser.requirements["JavaScript"]["status"] == "Held"


def test_provider_failure_for_exact_demo_goal_restores_the_eight_demo_skills(
    tmp_path,
) -> None:
    provider = FakeGoalSkillSuggestionProvider([33])
    test_app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )

    with TestClient(test_app) as client:
        client.put(
            "/profile",
            data={
                "goal": "Build a Node.js microservice",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )
        provider.result = RuntimeError("provider unavailable")
        response = client.put(
            "/profile",
            data={
                "goal": "Build a task-tracker REST API with Python/FastAPI",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )

    assert response.status_code == 200
    assert len(provider.calls) == 2
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert set(parser.requirements) == {
        "Python",
        "API",
        "REST API",
        "FastAPI",
        "SQL",
        "SQLite",
        "Docker",
        "Automation Testing",
        "QA",
    }
    assert parser.requirements["Automation Testing"]["kind"] == "Goal skill"
    assert parser.requirements["QA"]["kind"] == "Prerequisite"


def test_unmatched_goal_keeps_existing_requirements_and_shows_notice(tmp_path) -> None:
    provider = FakeGoalSkillSuggestionProvider(RuntimeError("provider unavailable"))
    test_app = create_app(
        database_path=tmp_path / "learner.db",
        goal_skill_suggestion_provider=provider,
    )

    with TestClient(test_app) as client:
        client.post("/goal/skills", data={"skill_id": "33", "q": "node"})
        response = client.put(
            "/profile",
            data={
                "goal": "Become a more thoughtful and patient collaborator",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )

    assert response.status_code == 200
    assert "No catalog skills matched this goal" in response.text
    parser = GoalRequirementParser()
    parser.feed(response.text)
    assert parser.requirements["Node.js"]["kind"] == "Goal skill"
    assert parser.requirements["Python"]["kind"] == "Goal skill"


def test_suggested_requirements_survive_restart_without_another_agent_call(
    tmp_path,
) -> None:
    database_path = tmp_path / "learner.db"
    provider = FakeGoalSkillSuggestionProvider([33])
    with TestClient(
        create_app(
            database_path=database_path,
            goal_skill_suggestion_provider=provider,
        )
    ) as client:
        changed = client.put(
            "/profile",
            data={
                "goal": "Build a Node.js service",
                "skill_ids": ["7", "26", "9"],
                "proficiency_levels": ["Intermediate", "Basic", "Basic"],
                "years_experience": ["2", "0", "0"],
            },
        )

    with TestClient(
        create_app(
            database_path=database_path,
            goal_skill_suggestion_provider=provider,
        )
    ) as restarted_client:
        reloaded = restarted_client.get("/")

    assert changed.status_code == 200
    assert reloaded.status_code == 200
    assert len(provider.calls) == 1
    parser = GoalRequirementParser()
    parser.feed(reloaded.text)
    assert parser.requirements["Node.js"]["kind"] == "Goal skill"


def test_dashboard_marks_catalog_only_ancestors_as_prerequisites(tmp_path) -> None:
    catalog_path = tmp_path / "skills.json"
    catalog_path.write_text(
        json.dumps(
            [
                {"id": 7, "name": "JavaScript", "parent_id": None},
                {"id": 26, "name": "TypeScript", "parent_id": 7},
                {"id": 9, "name": "React.js", "parent_id": 7},
                {"id": 75, "name": "Python", "parent_id": None},
                {"id": 221, "name": "API", "parent_id": None},
                {"id": 377, "name": "REST API", "parent_id": 221},
                {"id": 430, "name": "FastAPI", "parent_id": 75},
                {"id": 92, "name": "SQL", "parent_id": None},
                {"id": 277, "name": "SQLite", "parent_id": 92},
                {"id": 13, "name": "Docker", "parent_id": 1000},
                {"id": 1000, "name": "Container Fundamentals", "parent_id": None},
                {"id": 386, "name": "QA", "parent_id": None},
                {"id": 414, "name": "Automation Testing", "parent_id": 386},
            ]
        ),
        encoding="utf-8",
    )
    test_app = create_app(
        database_path=tmp_path / "learner.db", skill_catalog_path=catalog_path
    )

    with TestClient(test_app) as client:
        response = client.get("/")

    assert response.status_code == 200
    parser = GoalRequirementParser()
    parser.feed(response.text)

    assert parser.requirements["Container Fundamentals"]["kind"] == "Prerequisite"
    assert parser.requirements["Docker"]["prerequisites"] == [
        "Prerequisite: Container Fundamentals"
    ]
