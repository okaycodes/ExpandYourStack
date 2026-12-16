from dataclasses import dataclass

from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.features.goals.models import Goal
from app.features.goals.schemas import GoalDeletionError, GoalDeletionUnavailable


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


def delete_goal(session: Session, learner_id: int, goal_id: int, active_goal_id: int) -> None:
    """Remove an inactive owned goal and its FK-owned records atomically."""
    try:
        get_goal(session, learner_id, goal_id)
        if goal_id == active_goal_id:
            raise GoalDeletionError("Make another goal active before deleting this goal.")
        session.execute(delete(Goal).where(Goal.id == goal_id, Goal.learner_profile_id == learner_id))
        session.commit()
    except ValueError as error:
        session.rollback()
        raise GoalDeletionError("This saved goal is unavailable. Choose another goal.") from error
    except SQLAlchemyError as error:
        session.rollback()
        raise GoalDeletionUnavailable("Could not delete your goal. Please try again.") from error
