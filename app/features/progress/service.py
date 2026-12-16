from sqlalchemy.orm import Session

from app.features.gap_analysis.service import (
    GoalRequirementGraph,
    GoalRequirementStatus,
    get_goal_requirement_graph_for_profile,
)
from app.features.learning_paths import order_learning_path
from app.features.progress.errors import SkillNotRequiredError
from app.features.progress.path import LearningPathView, derive_learning_path
from app.features.skill_catalog import Skill, SkillGraph
from app.features.skill_profile.service import (
    LearnerProfileView,
    add_skill,
    get_learner_profile_view,
)


def get_current_learning_path(
    session: Session, graph: SkillGraph, *, profile: LearnerProfileView | None = None
) -> LearningPathView:
    if profile is None:
        profile = get_learner_profile_view(session, graph)
    requirements = get_goal_requirement_graph_for_profile(session, graph, profile)
    return build_learning_path_view(profile, requirements)


def build_learning_path_view(
    profile: LearnerProfileView, requirements: GoalRequirementGraph
) -> LearningPathView:
    ordered_skills = order_learning_path(
        requirement.skill for requirement in requirements.skills
    )
    held_skill_ids = {item.skill.id for item in profile.skills}
    return derive_learning_path(ordered_skills, held_skill_ids)


def complete_requirement(
    session: Session, graph: SkillGraph, skill_id: int
) -> Skill:
    profile = get_learner_profile_view(session, graph)
    requirements = get_goal_requirement_graph_for_profile(
        session, graph, profile
    )
    requirement = next(
        (item for item in requirements.skills if item.skill.id == skill_id), None
    )
    if requirement is None:
        raise SkillNotRequiredError(
            f"Skill {skill_id} is not a requirement for the current goal"
        )
    if requirement.status is GoalRequirementStatus.MISSING:
        add_skill(session, graph, skill_id)
    return requirement.skill
