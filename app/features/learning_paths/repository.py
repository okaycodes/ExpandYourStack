from collections.abc import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.learning_paths.models import LearningPath, LearningPathStep
from app.features.learning_paths.schemas import SavedStepContext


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


def saved_steps_for_goal(session: Session, goal_id: int) -> tuple[tuple[int, int], ...]:
    return tuple((row[0], row[1]) for row in session.execute(
        select(LearningPathStep.id, LearningPathStep.skill_id).join(
            LearningPath, LearningPath.id == LearningPathStep.path_id
        ).where(LearningPath.goal_id == goal_id)))


def saved_step_context(session: Session, goal_id: int, skill_id: int) -> SavedStepContext | None:
    row = session.execute(select(
        LearningPath.goal_id, LearningPath.id, LearningPathStep.id,
        LearningPathStep.skill_id, LearningPathStep.incarnation,
    ).join(LearningPathStep, LearningPathStep.path_id == LearningPath.id).where(
        LearningPath.goal_id == goal_id, LearningPathStep.skill_id == skill_id,
    )).one_or_none()
    return SavedStepContext(*row) if row is not None else None
