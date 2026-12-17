"""Save task checks without changing held skills or learning requirements."""
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.features.agent.errors import PracticeError
from app.features.agent.repository import get_challenge, get_challenge_task, save_task_completion
from app.features.agent.schemas import TaskCompletionUpdate
from app.features.goals.service import get_goal
from app.features.learning_paths.service import get_saved_step_context
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view


def set_task_completion(session: Session, graph: SkillGraph, update: TaskCompletionUpdate) -> None:
    try:
        profile = get_learner_profile_view(session, graph)
        get_goal(session, profile.id, update.goal_id)
        origin = get_saved_step_context(session, update.goal_id, update.skill_id)
        challenge = get_challenge(session, update.challenge_id)
        task = get_challenge_task(session, update.challenge_id, update.task_id)
        if (origin is None or challenge is None or task is None
                or challenge.step_id != origin.step_id
                or challenge.step_incarnation != origin.incarnation
                or update.step_incarnation != origin.incarnation):
            raise ValueError("Task origin is unavailable")
        save_task_completion(session, task, update.done)
    except ValueError as error:
        session.rollback()
        raise PracticeError("This saved task is unavailable. Reload Coach and try again.") from error
    except SQLAlchemyError as error:
        session.rollback()
        raise PracticeError("Could not save your task check. Your previous saved state is unchanged. Please try again.") from error
