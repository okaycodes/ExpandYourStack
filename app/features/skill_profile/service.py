from dataclasses import dataclass
from collections.abc import Callable
from typing import TypeVar

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.features.goals.service import create_goal, get_goal
from app.features.skill_catalog import Skill, SkillGraph
from app.features.skill_profile.errors import ProfileError, ProfileSaveError, UnknownSkillError
from app.features.skill_profile.models import LearnerProfile, ProfileSkill
from app.features.skill_profile.repository import (
    get_learner_profile,
    save_learner_profile,
)
from app.features.skill_profile.schemas import Proficiency, SkillEntry

DEMO_GOAL = "Build a task-tracker REST API with Python/FastAPI"
PreparedRequirements = TypeVar("PreparedRequirements")


@dataclass(frozen=True)
class DemoSkill:
    catalog_name: str
    proficiency: Proficiency
    years_experience: int


DEMO_SKILLS = (
    DemoSkill("JavaScript", Proficiency.INTERMEDIATE, 2),
    DemoSkill("TypeScript", Proficiency.BASIC, 0),
    DemoSkill("React.js", Proficiency.BASIC, 0),
)


def is_demo_goal(goal: str) -> bool:
    return goal == DEMO_GOAL


@dataclass(frozen=True)
class ProfileSkillView:
    skill: Skill
    proficiency_level: str
    years_experience: int


@dataclass(frozen=True)
class LearnerProfileView:
    id: int
    goal: str
    active_goal_id: int
    skills: tuple[ProfileSkillView, ...]


@dataclass(frozen=True)
class ProfileSummary:
    total: int
    intermediate_plus: int
    basic: int
    average: float | None


def summarize_profile(profile: LearnerProfileView) -> ProfileSummary:
    total = len(profile.skills)
    basic = sum(item.proficiency_level == Proficiency.BASIC for item in profile.skills)
    years = sum(item.years_experience for item in profile.skills)
    return ProfileSummary(total, total - basic, basic, years / total if total else None)


def ensure_demo_profile(session: Session, graph: SkillGraph) -> int:
    profile = get_learner_profile(session)
    if profile is None:
        profile = LearnerProfile()
        profile.skills = [
            ProfileSkill(
                skill_id=graph.get_skill_by_name(demo_skill.catalog_name).id,
                proficiency_level=demo_skill.proficiency.value,
                years_experience=demo_skill.years_experience,
            )
            for demo_skill in DEMO_SKILLS
        ]
        session.add(profile)
        session.flush()
        profile.active_goal_id = create_goal(session, profile.id, DEMO_GOAL)
        save_learner_profile(session, profile)
    return profile.id


def _require_profile(session: Session) -> LearnerProfile:
    profile = get_learner_profile(session)
    if profile is None:
        raise RuntimeError("The demo learner profile has not been initialized")
    return profile


def get_learner_profile_view(
    session: Session, graph: SkillGraph
) -> LearnerProfileView:
    profile = _require_profile(session)
    active_goal_id = profile.active_goal_id
    if active_goal_id is None:
        raise RuntimeError("The learner profile has no active goal")
    return LearnerProfileView(
        id=profile.id,
        goal=_normalize_goal(get_goal(session, profile.id, active_goal_id).description),
        active_goal_id=active_goal_id,
        skills=tuple(
            ProfileSkillView(
                skill=graph.get_skill(profile_skill.skill_id),
                proficiency_level=profile_skill.proficiency_level,
                years_experience=profile_skill.years_experience,
            )
            for profile_skill in sorted(profile.skills, key=lambda item: item.skill_id)
        ),
    )


def _normalize_goal(goal: str) -> str:
    return goal.strip().replace("\r\n", "\n").replace("\r", "\n")


def _validated_goal(goal: str) -> str:
    goal = _normalize_goal(goal)
    if not goal:
        raise ProfileError("Enter a learning goal.")
    return goal


def save_goal(session: Session, graph: SkillGraph, goal: str) -> LearnerProfileView:
    return _save_profile(session, graph, goal, skills=None)


def save_profile(
    session: Session,
    graph: SkillGraph,
    goal: str,
    skills: list[SkillEntry],
) -> LearnerProfileView:
    return _save_profile(session, graph, goal, skills)


def save_goal_change(
    session: Session,
    graph: SkillGraph,
    goal: str,
    prepare_requirements: Callable[[str, str], PreparedRequirements | None],
    initialize_requirements: Callable[[int, PreparedRequirements], str | None],
    skills: list[SkillEntry] | None = None,
) -> tuple[LearnerProfileView, str | None]:
    """Persist goal changes atomically after preparing provider suggestions."""
    try:
        goal = _validated_goal(goal)
        previous_goal = get_learner_profile_view(session, graph).goal
        prepared = None
        if previous_goal != goal:
            # Release the read transaction before waiting on the suggestion provider.
            session.rollback()
            prepared = prepare_requirements(previous_goal, goal)
        profile = _save_profile(session, graph, goal, skills, commit=False)
        notice = (
            initialize_requirements(profile.active_goal_id, prepared)
            if prepared is not None
            else None
        )
        session.commit()
    except SQLAlchemyError as error:
        session.rollback()
        raise ProfileSaveError("Could not save your goal. Please try again.") from error
    return profile, notice


def _save_profile(
    session: Session,
    graph: SkillGraph,
    goal: str,
    skills: list[SkillEntry] | None,
    *,
    commit: bool = True,
) -> LearnerProfileView:
    goal = _validated_goal(goal)
    profile = _require_profile(session)
    active_goal_id = profile.active_goal_id
    if active_goal_id is None:
        raise RuntimeError("The learner profile has no active goal")
    if skills is not None:
        _replace_skills(profile, graph, skills)
    if _normalize_goal(get_goal(session, profile.id, active_goal_id).description) != goal:
        profile.active_goal_id = create_goal(session, profile.id, goal)
    if commit:
        save_learner_profile(session, profile)
    else:
        session.flush()
    return get_learner_profile_view(session, graph)


def _replace_skills(
    profile: LearnerProfile, graph: SkillGraph, skills: list[SkillEntry]
) -> None:
    for entry in skills:
        _require_catalog_skill(graph, entry.skill_id)

    profile_skills = {skill.skill_id: skill for skill in profile.skills}
    updated_skills: list[ProfileSkill] = []
    for entry in skills:
        profile_skill = profile_skills.get(entry.skill_id)
        if profile_skill is None:
            profile_skill = ProfileSkill(
                skill_id=entry.skill_id,
                proficiency_level=entry.proficiency.value,
                years_experience=entry.years_experience,
            )
        else:
            profile_skill.proficiency_level = entry.proficiency.value
            profile_skill.years_experience = entry.years_experience
        updated_skills.append(profile_skill)
    profile.skills = updated_skills


def add_skill(
    session: Session,
    graph: SkillGraph,
    skill_id: int,
) -> LearnerProfileView:
    return add_skill_entry(session, graph, SkillEntry(skill_id=skill_id))


def add_skill_entry(
    session: Session, graph: SkillGraph, entry: SkillEntry
) -> LearnerProfileView:
    _require_catalog_skill(graph, entry.skill_id)
    profile = _require_profile(session)
    if any(skill.skill_id == entry.skill_id for skill in profile.skills):
        raise ProfileError(f"Skill {entry.skill_id} is already in the profile")

    profile.skills.append(
        ProfileSkill(
            skill_id=entry.skill_id,
            proficiency_level=entry.proficiency.value,
            years_experience=entry.years_experience,
        )
    )
    save_learner_profile(session, profile)
    return get_learner_profile_view(session, graph)


def edit_skill(
    session: Session, graph: SkillGraph, entry: SkillEntry
) -> LearnerProfileView:
    profile = _require_profile(session)
    for item in profile.skills:
        if item.skill_id == entry.skill_id:
            item.proficiency_level = entry.proficiency.value
            item.years_experience = entry.years_experience
            save_learner_profile(session, profile)
            return get_learner_profile_view(session, graph)
    raise ProfileError("This skill is no longer in your profile.")


def remove_skill(
    session: Session, graph: SkillGraph, skill_id: int
) -> LearnerProfileView:
    _require_catalog_skill(graph, skill_id)
    profile = _require_profile(session)
    profile.skills = [
        skill for skill in profile.skills if skill.skill_id != skill_id
    ]
    save_learner_profile(session, profile)
    return get_learner_profile_view(session, graph)


def _require_catalog_skill(graph: SkillGraph, skill_id: int) -> Skill:
    try:
        return graph.get_skill(skill_id)
    except KeyError as error:
        raise UnknownSkillError(f"Skill {skill_id} is not in the catalog") from error


def activate_goal(session: Session, goal_id: int) -> None:
    """Select an owned saved goal without changing requirements or held skills."""
    profile = _require_profile(session)
    try:
        get_goal(session, profile.id, goal_id)
    except ValueError as error:
        raise ProfileError("This saved goal is unavailable. Choose another goal.") from error
    try:
        profile.active_goal_id = goal_id
        session.commit()
    except SQLAlchemyError as error:
        session.rollback()
        raise ProfileSaveError("Could not activate your goal. Please try again.") from error
