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
