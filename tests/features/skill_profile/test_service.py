import pytest

from app.core.database import create_database_engine, create_session_factory
from app.core.migrations import upgrade_database
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.errors import ProfileError, UnknownSkillError
from app.features.skill_profile.schemas import Proficiency, SkillEntry
from app.features.skill_profile.service import (
    add_skill,
    ensure_demo_profile,
    get_learner_profile_view,
    remove_skill,
    save_profile,
)
from app.main import DEFAULT_SKILL_CATALOG_PATH


@pytest.fixture
def profile_context(tmp_path):
    engine = create_database_engine(tmp_path / "learner.db")
    upgrade_database(engine)
    graph = SkillGraph.from_file(DEFAULT_SKILL_CATALOG_PATH)
    session_factory = create_session_factory(engine)
    with session_factory() as session:
        ensure_demo_profile(session, graph)
        yield session, graph
    engine.dispose()


def test_save_profile_updates_goal_and_skill_entries(profile_context) -> None:
    session, graph = profile_context

    profile = save_profile(
        session,
        graph,
        "Build an event API",
        [
            SkillEntry(
                skill_id=7,
                proficiency=Proficiency.EXPERT,
                years_experience=6,
            )
        ],
    )

    assert profile.goal == "Build an event API"
    assert len(profile.skills) == 1
    assert profile.skills[0].proficiency_level == Proficiency.EXPERT.value
    assert profile.skills[0].years_experience == 6


def test_save_profile_rejects_unknown_skill_without_saving(profile_context) -> None:
    session, graph = profile_context
    original = get_learner_profile_view(session, graph)

    with pytest.raises(UnknownSkillError):
        save_profile(
            session,
            graph,
            "Do not save this goal",
            [SkillEntry(skill_id=9999)],
        )

    saved = get_learner_profile_view(session, graph)
    assert saved == original


def test_add_skill_uses_basic_level_and_zero_years(profile_context) -> None:
    session, graph = profile_context

    profile = add_skill(session, graph, 33)

    added_skill = next(item for item in profile.skills if item.skill.id == 33)
    assert added_skill.proficiency_level == Proficiency.BASIC.value
    assert added_skill.years_experience == 0


def test_add_skill_rejects_unknown_catalog_skill(profile_context) -> None:
    session, graph = profile_context

    with pytest.raises(UnknownSkillError):
        add_skill(session, graph, 9999)


def test_add_skill_rejects_a_skill_already_in_the_profile(profile_context) -> None:
    session, graph = profile_context

    with pytest.raises(ProfileError):
        add_skill(session, graph, 7)


def test_remove_skill_removes_only_the_selected_skill(profile_context) -> None:
    session, graph = profile_context

    profile = remove_skill(session, graph, 9)

    assert {item.skill.id for item in profile.skills} == {7, 26}


def test_remove_skill_rejects_unknown_catalog_skill(profile_context) -> None:
    session, graph = profile_context

    with pytest.raises(UnknownSkillError):
        remove_skill(session, graph, 9999)
