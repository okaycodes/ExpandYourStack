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
        self._current_card: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "article" and ("class", "skill-card") in attrs:
            self._current_card = []

    def handle_data(self, data: str) -> None:
        if self._current_card is not None:
            self._current_card.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "article" and self._current_card is not None:
            self.cards.append(" ".join(" ".join(self._current_card).split()))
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
    assert "4 years of experience" in response.text
    assert "React.js" not in response.text
