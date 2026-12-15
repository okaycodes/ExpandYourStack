from sqlalchemy.orm import Session

from app.features.gap_analysis.service import (
    GoalRequirementStatus,
    get_goal_requirement_graph_for_profile,
)
from app.features.progress.errors import SkillNotRequiredError
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import (
    LearnerProfileView,
    add_skill,
    get_learner_profile_view,
)


def complete_requirement(
    session: Session, graph: SkillGraph, skill_id: int
) -> LearnerProfileView:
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
    if requirement.status is GoalRequirementStatus.HELD:
        return profile
    return add_skill(session, graph, skill_id)
