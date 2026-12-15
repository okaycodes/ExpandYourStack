from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.gap_analysis.models import GoalRequirementSet


def get_goal_requirement_set(
    session: Session, learner_profile_id: int
) -> GoalRequirementSet | None:
    return session.scalar(
        select(GoalRequirementSet).where(
            GoalRequirementSet.learner_profile_id == learner_profile_id
        )
    )


def save_goal_requirement_set(
    session: Session, requirement_set: GoalRequirementSet
) -> None:
    session.add(requirement_set)
    session.commit()
