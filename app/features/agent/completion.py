"""Complete the current skill only from a fully checked, owned challenge."""
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.features.agent.errors import PracticeError
from app.features.agent.repository import challenge_tasks, get_challenge
from app.features.agent.schemas import ChallengeReference
from app.features.goals.service import get_goal
from app.features.learning_paths.service import get_saved_step_context
from app.features.progress import get_current_learning_path
from app.features.progress.service import complete_requirement
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view


def complete_practice_skill(session: Session, graph: SkillGraph, reference: ChallengeReference) -> str:
    try:
        # Serialize this short eligibility check and write against other edits.
        # There is no provider call or external wait inside this transaction.
        session.connection().exec_driver_sql("BEGIN IMMEDIATE")
        profile = get_learner_profile_view(session, graph)
        get_goal(session, profile.id, reference.goal_id)
        active = get_current_learning_path(session, graph, profile=profile).active_step
        origin = get_saved_step_context(session, reference.goal_id, reference.skill_id)
        challenge = get_challenge(session, reference.challenge_id)
        tasks = challenge_tasks(session, reference.challenge_id)
        if (profile.active_goal_id != reference.goal_id or active is None
                or active.skill.id != reference.skill_id or origin is None or challenge is None
                or challenge.step_id != origin.step_id
                or challenge.step_incarnation != origin.incarnation
                or reference.step_incarnation != origin.incarnation
                or not tasks or not all(task.done for task in tasks)):
            raise ValueError("Challenge is no longer eligible")
        return complete_requirement(session, graph, reference.skill_id).name
    except ValueError as error:
        session.rollback()
        raise PracticeError("This challenge is not ready to complete the current skill. Reload Coach and check its saved tasks.") from error
    except SQLAlchemyError as error:
        session.rollback()
        raise PracticeError("Could not mark the skill complete. Your progress is unchanged. Please try again.") from error
