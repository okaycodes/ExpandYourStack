from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.learning_paths.models import LearningPath, LearningPathStep


def retain_path_steps(session: Session, goal_id: int, skill_ids: Iterable[int]) -> None:
    path = session.scalar(select(LearningPath).where(LearningPath.goal_id == goal_id))
    if path is None:
        path = LearningPath(goal_id=goal_id)
        session.add(path)
        session.flush()
    existing = set(session.scalars(
        select(LearningPathStep.skill_id).where(LearningPathStep.path_id == path.id)
    ))
    session.add_all(
        LearningPathStep(path_id=path.id, skill_id=skill_id)
        for skill_id in sorted(set(skill_ids) - existing)
    )
    session.flush()
