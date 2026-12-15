from dataclasses import dataclass

from sqlalchemy.orm import Session

from app.features.gap_analysis.service import (
    GoalRequirementGraph,
    get_goal_requirement_graph_for_profile,
)
from app.features.progress import (
    LearningPathStatus,
    LearningPathView,
    build_learning_path_view,
)
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import LearnerProfileView, get_learner_profile_view


@dataclass(frozen=True)
class GoalMetrics:
    current: int
    total: int
    completed: int

    @property
    def remaining(self) -> int:
        return self.total - self.completed

    @property
    def percent(self) -> int:
        if not self.total:
            return 0
        # Round half percentages up, including 1 of 8 (12.5%).
        return (100 * self.completed + self.total // 2) // self.total


@dataclass(frozen=True)
class DashboardView:
    profile: LearnerProfileView
    goal_requirements: GoalRequirementGraph
    learning_path: LearningPathView

    @property
    def metrics(self) -> GoalMetrics:
        steps = self.learning_path.steps
        return GoalMetrics(
            current=len(self.profile.skills),
            total=len(steps),
            completed=sum(step.status is LearningPathStatus.COMPLETED for step in steps),
        )


def get_dashboard_view(session: Session, graph: SkillGraph) -> DashboardView:
    profile = get_learner_profile_view(session, graph)
    requirements = get_goal_requirement_graph_for_profile(session, graph, profile)
    return DashboardView(
        profile=profile,
        goal_requirements=requirements,
        learning_path=build_learning_path_view(profile, requirements),
    )
