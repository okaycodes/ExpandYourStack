import asyncio

from openai import OpenAIError
from app.features.agent.practice_provider import PracticeProvider, PracticeCredentialsUnavailable
from app.features.agent.schemas import PracticeContent, PracticeContext, PracticeSkillContext
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.features.agent.local_practice import LOCAL_PRACTICE
from app.features.agent.repository import save_challenge, latest_challenge
from app.features.agent.errors import PracticeError
from app.features.learning_paths.service import get_saved_step_context, saved_step_context_exists, get_saved_steps
from app.features.progress import get_current_learning_path
from app.features.skill_profile.service import get_learner_profile_view
from app.features.skill_catalog import SkillGraph


PROVIDER_DEADLINE_SECONDS = 60


async def create_practice(session: Session, graph: SkillGraph, provider: PracticeProvider) -> bool:
    profile = get_learner_profile_view(session, graph)
    active = get_current_learning_path(session, graph, profile=profile).active_step
    if active is None:
        raise PracticeError("There is no Active step. Add a goal skill or review your completed path.")
    origin = get_saved_step_context(session, profile.active_goal_id, active.skill.id)
    context = PracticeContext(goal=profile.goal, active_skill=active.skill.name,
        held_skills=[PracticeSkillContext(name=item.skill.name, proficiency=item.proficiency_level,
                    years_experience=item.years_experience) for item in profile.skills])
    session.rollback()
    reason = None
    content = None
    source = "AI challenge"
    try:
        async with asyncio.timeout(PROVIDER_DEADLINE_SECONDS):
            result = await provider.generate_practice(context)
        content = PracticeContent.model_validate(result)
    except PracticeCredentialsUnavailable:
        reason = "AI credentials are unavailable. Using reviewed local practice."
    except TimeoutError:
        reason = "AI took too long. Using reviewed local practice."
    except (OpenAIError, OSError):
        reason = "AI is unavailable. Using reviewed local practice."
    except ValueError:
        reason = "AI returned unusable practice. Using reviewed local practice."
    if reason is not None:
        content = LOCAL_PRACTICE.get(active.skill.id)
        source = "Local challenge"
    if content is None:
        raise PracticeError("Local practice is not yet available for this skill. Initial coverage supports the demo skills. Please try another step later.")
    if origin is None:
        raise PracticeError("This saved step is unavailable. Reload and try again.")
    # End the capture transaction before any future external generation call.
    session.rollback()
    try:
        if not saved_step_context_exists(session, origin):
            session.rollback()
            return True
        save_challenge(session, origin, content, source=source, fallback_reason=reason)
        current = get_learner_profile_view(session, graph)
        current_active = get_current_learning_path(session, graph, profile=current).active_step
        return current != profile or current_active is None or current_active.skill.id != active.skill.id
    except SQLAlchemyError as error:
        session.rollback()
        raise PracticeError("Could not save your practice challenge. Please try again.") from error


def get_latest_practice(session: Session, goal_id: int, graph: SkillGraph):
    steps = dict(get_saved_steps(session, goal_id))
    result = latest_challenge(session, tuple(steps))
    if result is None:
        return None
    challenge, tasks = result
    return {"challenge": challenge, "tasks": tasks,
            "skill": graph.get_skill(steps[challenge.step_id]).name}
