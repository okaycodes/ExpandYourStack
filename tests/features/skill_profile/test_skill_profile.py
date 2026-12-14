from html.parser import HTMLParser

from fastapi.testclient import TestClient

from app.core.database import create_database_engine, create_session_factory
from app.core.migrations import upgrade_database
from app.features.skill_profile.models import LearnerProfile, ProfileSkill
from app.main import create_app


class SkillCardParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.cards: list[str] = []
        self._current_card: dict[str, list[str] | str] | None = None
        self._captured_field: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if tag == "article" and ("class", "skill-card") in attrs:
            self._current_card = {"name": [], "level": [], "years": ""}
        elif tag == "h3" and self._current_card is not None:
            self._captured_field = "name"
        elif (
            tag == "option"
            and self._current_card is not None
            and "selected" in attributes
        ):
            self._captured_field = "level"
        elif (
            tag == "input"
            and self._current_card is not None
            and attributes.get("name") == "years_experience"
        ):
            self._current_card["years"] = attributes["value"] or ""

    def handle_data(self, data: str) -> None:
        if self._current_card is not None and self._captured_field is not None:
            field_content = self._current_card[self._captured_field]
            assert isinstance(field_content, list)
            field_content.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"h3", "option"}:
            self._captured_field = None
        elif tag == "article" and self._current_card is not None:
            name = " ".join(self._current_card["name"])
            level = " ".join(self._current_card["level"])
            years = self._current_card["years"]
            assert isinstance(name, str)
            assert isinstance(level, str)
            assert isinstance(years, str)
            experience_unit = "year" if years == "1" else "years"
            self.cards.append(
                f"{name} {level} {years} {experience_unit} of experience"
            )
            self._current_card = None


def test_dashboard_shows_the_seeded_learner_profile(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "Build a task-tracker REST API with Python/FastAPI" in response.text
    parser = SkillCardParser()
    parser.feed(response.text)
    assert set(parser.cards) == {
        "JavaScript Intermediate 2 years of experience",
        "TypeScript Basic 0 years of experience",
        "React.js Basic 0 years of experience",
    }


def test_dashboard_provides_a_prefilled_goal_edit_form(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert 'action="/profile"' in response.text
    assert 'name="goal"' in response.text
    assert "Build a task-tracker REST API with Python/FastAPI" in response.text
    assert "Save profile" in response.text


def test_dashboard_provides_editable_controls_for_profile_skills(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert 'name="skill_ids" value="7"' in response.text
    assert 'name="proficiency_levels"' in response.text
    assert 'value="Intermediate" selected' in response.text
    assert 'name="years_experience"' in response.text
    assert 'value="2"' in response.text


def test_dashboard_offers_skills_from_catalog_to_add(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert 'name="add_skill_id"' in response.text
    assert '<option value="33">Node.js</option>' in response.text


def test_learner_can_add_a_skill_from_the_catalog_selector(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    form_data = {
        "goal": "Build a task-tracker REST API with Python/FastAPI",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
        "add_skill_id": "33",
        "add_skill": "1",
    }

    with TestClient(test_app) as client:
        response = client.post("/profile", data=form_data)

    assert response.status_code == 200
    parser = SkillCardParser()
    parser.feed(response.text)
    assert "Node.js Basic 0 years of experience" in parser.cards


def test_existing_profile_is_not_reseeded_on_application_startup(tmp_path) -> None:
    database_path = tmp_path / "learner.db"
    engine = create_database_engine(database_path)
    upgrade_database(engine)
    session_factory = create_session_factory(engine)
    with session_factory() as session:
        profile = LearnerProfile(id=1, goal="My saved learning goal")
        profile.skills = [
            ProfileSkill(
                skill_id=7,
                proficiency_level="Expert",
                years_experience=4,
            )
        ]
        session.add(profile)
        session.commit()
    engine.dispose()

    with TestClient(create_app(database_path=database_path)) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "My saved learning goal" in response.text
    assert "JavaScript" in response.text
    assert "Expert" in response.text
    parser = SkillCardParser()
    parser.feed(response.text)
    assert parser.cards == ["JavaScript Expert 4 years of experience"]


def test_learner_can_update_goal_and_see_it_after_reload(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    updated_goal = "Build an event-booking API with FastAPI"

    with TestClient(test_app) as client:
        response = client.post("/profile", data={"goal": updated_goal})
        dashboard = client.get("/")

    assert response.status_code == 200
    assert updated_goal in response.text
    assert updated_goal in dashboard.text


def test_profile_edits_survive_application_restart(tmp_path) -> None:
    database_path = tmp_path / "learner.db"
    updated_goal = "Build an event-booking API with FastAPI"
    profile_data = {
        "goal": updated_goal,
        "skills_submitted": "1",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Advanced", "Basic", "Basic"],
        "years_experience": ["5", "0", "0"],
    }

    with TestClient(create_app(database_path=database_path)) as client:
        response = client.post("/profile", data=profile_data)
        assert response.status_code == 200

    with TestClient(create_app(database_path=database_path)) as restarted_client:
        dashboard = restarted_client.get("/")

    assert updated_goal in dashboard.text
    parser = SkillCardParser()
    parser.feed(dashboard.text)
    assert set(parser.cards) == {
        "JavaScript Advanced 5 years of experience",
        "TypeScript Basic 0 years of experience",
        "React.js Basic 0 years of experience",
    }


def test_learner_can_change_skill_proficiency_and_experience(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "Build a task-tracker REST API with Python/FastAPI",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Advanced", "Basic", "Basic"],
        "years_experience": ["5", "0", "0"],
    }

    with TestClient(test_app) as client:
        response = client.post("/profile", data=profile_data)

    assert response.status_code == 200
    parser = SkillCardParser()
    parser.feed(response.text)
    assert set(parser.cards) == {
        "JavaScript Advanced 5 years of experience",
        "TypeScript Basic 0 years of experience",
        "React.js Basic 0 years of experience",
    }


def test_learner_can_add_a_skill_from_the_catalog(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "Build a task-tracker REST API with Python/FastAPI",
        "skill_ids": ["7", "26", "9", "33"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic", "Advanced"],
        "years_experience": ["2", "0", "0", "3"],
    }

    with TestClient(test_app) as client:
        response = client.post("/profile", data=profile_data)

    assert response.status_code == 200
    parser = SkillCardParser()
    parser.feed(response.text)
    assert set(parser.cards) == {
        "JavaScript Intermediate 2 years of experience",
        "TypeScript Basic 0 years of experience",
        "React.js Basic 0 years of experience",
        "Node.js Advanced 3 years of experience",
    }


def test_unknown_skill_is_rejected_without_changing_saved_profile(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "This invalid update must not be saved",
        "skill_ids": ["7", "26", "9", "9999"],
        "proficiency_levels": ["Expert", "Basic", "Basic", "Advanced"],
        "years_experience": ["8", "0", "0", "1"],
    }

    with TestClient(test_app, raise_server_exceptions=False) as client:
        original_dashboard = client.get("/")
        response = client.post("/profile", data=profile_data)
        saved_dashboard = client.get("/")

    assert response.status_code == 422
    assert saved_dashboard.text == original_dashboard.text


def test_unknown_skill_cannot_be_removed_to_bypass_catalog_validation(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "This invalid update must not be saved",
        "skills_submitted": "1",
        "skill_ids": ["7", "26", "9", "9999"],
        "proficiency_levels": ["Expert", "Basic", "Basic", "Advanced"],
        "years_experience": ["8", "0", "0", "1"],
        "remove_skill_id": "9999",
    }

    with TestClient(test_app, raise_server_exceptions=False) as client:
        original_dashboard = client.get("/")
        response = client.post("/profile", data=profile_data)
        saved_dashboard = client.get("/")

    assert response.status_code == 422
    assert saved_dashboard.text == original_dashboard.text


def test_learner_can_remove_a_skill_from_the_profile(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "Build a task-tracker REST API with Python/FastAPI",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Intermediate", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
        "remove_skill_id": "9",
        "add_skill_id": "92",
    }

    with TestClient(test_app) as client:
        response = client.post("/profile", data=profile_data)

    assert response.status_code == 200
    parser = SkillCardParser()
    parser.feed(response.text)
    assert set(parser.cards) == {
        "JavaScript Intermediate 2 years of experience",
        "TypeScript Basic 0 years of experience",
    }


def test_learner_can_remove_the_last_skill_from_the_profile(tmp_path) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")

    with TestClient(test_app) as client:
        client.post(
            "/profile",
            data={
                "goal": "Build a task-tracker REST API with Python/FastAPI",
                "skill_ids": ["7"],
                "proficiency_levels": ["Intermediate"],
                "years_experience": ["2"],
            },
        )
        response = client.post(
            "/profile",
            data={
                "goal": "Build a task-tracker REST API with Python/FastAPI",
                "skills_submitted": "1",
                "skill_ids": ["7"],
                "proficiency_levels": ["Intermediate"],
                "years_experience": ["2"],
                "remove_skill_id": "7",
            },
        )

    assert response.status_code == 200
    parser = SkillCardParser()
    parser.feed(response.text)
    assert parser.cards == []


def test_invalid_proficiency_is_rejected_without_changing_saved_profile(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "This invalid update must not be saved",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Wizard", "Basic", "Basic"],
        "years_experience": ["2", "0", "0"],
    }

    with TestClient(test_app, raise_server_exceptions=False) as client:
        original_dashboard = client.get("/")
        response = client.post("/profile", data=profile_data)
        saved_dashboard = client.get("/")

    assert response.status_code == 422
    assert saved_dashboard.text == original_dashboard.text


def test_negative_experience_is_rejected_without_changing_saved_profile(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "This invalid update must not be saved",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Expert", "Basic", "Basic"],
        "years_experience": ["-1", "0", "0"],
    }

    with TestClient(test_app, raise_server_exceptions=False) as client:
        original_dashboard = client.get("/")
        response = client.post("/profile", data=profile_data)
        saved_dashboard = client.get("/")

    assert response.status_code == 422
    assert saved_dashboard.text == original_dashboard.text


def test_fractional_experience_is_rejected_without_changing_saved_profile(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "This invalid update must not be saved",
        "skill_ids": ["7", "26", "9"],
        "proficiency_levels": ["Expert", "Basic", "Basic"],
        "years_experience": ["1.5", "0", "0"],
        "skills_submitted": "1",
    }

    with TestClient(test_app, raise_server_exceptions=False) as client:
        original_dashboard = client.get("/")
        response = client.post("/profile", data=profile_data)
        saved_dashboard = client.get("/")

    assert response.status_code == 422
    assert saved_dashboard.text == original_dashboard.text


def test_duplicate_skill_ids_are_rejected_without_changing_saved_profile(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "This invalid update must not be saved",
        "skill_ids": ["7", "7", "26", "9"],
        "proficiency_levels": ["Expert", "Advanced", "Basic", "Basic"],
        "years_experience": ["8", "5", "0", "0"],
        "skills_submitted": "1",
    }

    with TestClient(test_app, raise_server_exceptions=False) as client:
        original_dashboard = client.get("/")
        response = client.post("/profile", data=profile_data)
        saved_dashboard = client.get("/")

    assert response.status_code == 422
    assert saved_dashboard.text == original_dashboard.text


def test_mismatched_skill_fields_are_rejected_without_changing_saved_profile(
    tmp_path,
) -> None:
    test_app = create_app(database_path=tmp_path / "learner.db")
    profile_data = {
        "goal": "This invalid update must not be saved",
        "skill_ids": ["7", "26"],
        "proficiency_levels": ["Expert"],
        "years_experience": ["8", "0"],
        "skills_submitted": "1",
    }

    with TestClient(test_app, raise_server_exceptions=False) as client:
        original_dashboard = client.get("/")
        response = client.post("/profile", data=profile_data)
        saved_dashboard = client.get("/")

    assert response.status_code == 422
    assert saved_dashboard.text == original_dashboard.text
