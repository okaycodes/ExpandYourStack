from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.goals.models import Goal


@dataclass(frozen=True)
class GoalView:
    id: int
    description: str


def create_goal(session: Session, learner_id: int, description: str) -> int:
    """Stage a goal in the caller's transaction."""
    goal = Goal(learner_profile_id=learner_id, description=description)
    session.add(goal)
    session.flush()
    return goal.id


def get_goal(session: Session, learner_id: int, goal_id: int) -> GoalView:
    goal = session.scalar(
        select(Goal).where(Goal.id == goal_id, Goal.learner_profile_id == learner_id)
    )
    if goal is None:
        raise ValueError("Goal does not belong to this learner")
    return GoalView(goal.id, goal.description)


def list_goals(session: Session, learner_id: int) -> tuple[GoalView, ...]:
    goals = session.scalars(
        select(Goal).where(Goal.learner_profile_id == learner_id).order_by(Goal.id)
    )
    return tuple(GoalView(goal.id, goal.description) for goal in goals)


def update_goal_description(
    session: Session, learner_id: int, goal_id: int, description: str
) -> None:
    """Keep the existing save action working until the creation slice replaces it."""
    goal = session.scalar(
        select(Goal).where(Goal.id == goal_id, Goal.learner_profile_id == learner_id)
    )
    if goal is None:
        raise ValueError("Goal does not belong to this learner")
    goal.description = description
