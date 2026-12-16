from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.gap_analysis.models import GoalRequirementSet


def get_goal_requirement_set(
    session: Session, goal_id: int
) -> GoalRequirementSet | None:
    return session.scalar(
        select(GoalRequirementSet).where(
            GoalRequirementSet.goal_id == goal_id
        )
    )


def save_goal_requirement_set(
    session: Session, requirement_set: GoalRequirementSet, *, commit: bool = True
) -> None:
    session.add(requirement_set)
    if commit:
        session.commit()
    else:
        session.flush()
