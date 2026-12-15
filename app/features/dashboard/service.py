from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.features.gap_analysis.service import (
    GoalRequirementGraph,
    get_goal_requirement_graph_for_profile,
)
from app.features.progress import LearningPathView, build_learning_path_view
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import LearnerProfileView, get_learner_profile_view


@dataclass(frozen=True)
class DashboardView:
    profile: LearnerProfileView
    goal_requirements: GoalRequirementGraph
    learning_path: LearningPathView


def get_dashboard_view(session: Session, graph: SkillGraph) -> DashboardView:
    profile = get_learner_profile_view(session, graph)
    requirements = get_goal_requirement_graph_for_profile(session, graph, profile)
    return DashboardView(
        profile=profile,
        goal_requirements=requirements,
        learning_path=build_learning_path_view(profile, requirements),
    )
