from sqlalchemy.orm import Session

from app.features.gap_analysis.service import get_goal_requirement_graph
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
    held_skill_ids = {item.skill.id for item in profile.skills}
    requirements = get_goal_requirement_graph(
        session, graph, profile.id, held_skill_ids
    )
    if skill_id not in {item.skill.id for item in requirements.skills}:
        raise SkillNotRequiredError(
            f"Skill {skill_id} is not a requirement for the current goal"
        )
    if skill_id in held_skill_ids:
        return profile
    return add_skill(session, graph, skill_id)
