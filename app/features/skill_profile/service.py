from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.features.skill_catalog import Skill, SkillGraph
from app.features.skill_profile.models import LearnerProfile, ProfileSkill
from app.features.skill_profile.repository import (
    get_learner_profile,
    save_learner_profile,
)

DEMO_GOAL = "Build a task-tracker REST API with Python/FastAPI"


@dataclass(frozen=True)
class DemoSkill:
    catalog_name: str
    proficiency_level: str
    years_experience: int


DEMO_SKILLS = (
    DemoSkill("JavaScript", "Intermediate", 2),
    DemoSkill("TypeScript", "Basic", 0),
    DemoSkill("React.js", "Basic", 0),
)
PROFICIENCY_LEVELS = ("Basic", "Intermediate", "Advanced", "Expert")


@dataclass(frozen=True)
class ProfileSkillView:
    skill: Skill
    proficiency_level: str
    years_experience: int


@dataclass(frozen=True)
class LearnerProfileView:
    goal: str
    skills: tuple[ProfileSkillView, ...]


def ensure_demo_profile(session: Session, graph: SkillGraph) -> None:
    if get_learner_profile(session) is not None:
        return

    profile = LearnerProfile(id=1, goal=DEMO_GOAL)
    profile.skills = [
        ProfileSkill(
            skill_id=graph.get_skill_by_name(demo_skill.catalog_name).id,
            proficiency_level=demo_skill.proficiency_level,
            years_experience=demo_skill.years_experience,
        )
        for demo_skill in DEMO_SKILLS
    ]
    save_learner_profile(session, profile)


def get_learner_profile_view(
    session: Session, graph: SkillGraph
) -> LearnerProfileView:
    profile = get_learner_profile(session)
    if profile is None:
        raise RuntimeError("The demo learner profile has not been initialized")
    return LearnerProfileView(
        goal=profile.goal,
        skills=tuple(
            ProfileSkillView(
                skill=graph.get_skill(profile_skill.skill_id),
                proficiency_level=profile_skill.proficiency_level,
                years_experience=profile_skill.years_experience,
            )
            for profile_skill in profile.skills
        ),
    )


def update_learner_goal(session: Session, goal: str) -> None:
    profile = get_learner_profile(session)
    if profile is None:
        raise RuntimeError("The demo learner profile has not been initialized")
    profile.goal = goal
    save_learner_profile(session, profile)


def validate_profile_skill_ids(graph: SkillGraph, skill_ids: list[int]) -> None:
    for skill_id in skill_ids:
        try:
            graph.get_skill(skill_id)
        except KeyError as error:
            raise ValueError(f"Skill {skill_id} is not in the catalog") from error


def validate_profile_proficiency_levels(proficiency_levels: list[str]) -> None:
    for proficiency_level in proficiency_levels:
        if proficiency_level not in PROFICIENCY_LEVELS:
            raise ValueError(f"Invalid proficiency level: {proficiency_level}")


def validate_profile_experience(years_experience: list[int]) -> None:
    if any(years < 0 for years in years_experience):
        raise ValueError("Years of experience must be nonnegative")


def validate_profile_skill_fields(
    skill_ids: list[int],
    proficiency_levels: list[str],
    years_experience: list[int],
) -> None:
    if not len(skill_ids) == len(proficiency_levels) == len(years_experience):
        raise ValueError("Each skill needs a proficiency level and years of experience")
    if len(skill_ids) != len(set(skill_ids)):
        raise ValueError("A skill can only appear once in the profile")


def update_profile_skills(
    session: Session,
    skill_ids: list[int],
    proficiency_levels: list[str],
    years_experience: list[int],
) -> None:
    profile = get_learner_profile(session)
    if profile is None:
        raise RuntimeError("The demo learner profile has not been initialized")

    profile_skills = {skill.skill_id: skill for skill in profile.skills}
    updated_skills: list[ProfileSkill] = []
    for skill_id, proficiency_level, years in zip(
        skill_ids, proficiency_levels, years_experience
    ):
        profile_skill = profile_skills.get(skill_id)
        if profile_skill is None:
            profile_skill = ProfileSkill(
                skill_id=skill_id,
                proficiency_level=proficiency_level,
                years_experience=years,
            )
        else:
            profile_skill.proficiency_level = proficiency_level
            profile_skill.years_experience = years
        updated_skills.append(profile_skill)
    profile.skills = updated_skills
    save_learner_profile(session, profile)
