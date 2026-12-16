from sqlalchemy import select
from sqlalchemy.orm import Session
from app.features.agent.models import PracticeChallenge, ChallengeTask
from app.features.agent.schemas import PracticeContent
from app.features.learning_paths.schemas import SavedStepContext


def save_challenge(session: Session, origin: SavedStepContext, content: PracticeContent, *, source: str = "Local challenge", fallback_reason: str | None = None) -> None:
    challenge = PracticeChallenge(step_id=origin.step_id, step_incarnation=origin.incarnation, title=content.title,
        introduction=content.introduction, expected_outcome=content.expected_outcome,
        estimated_minutes=content.estimated_minutes, source=source, fallback_reason=fallback_reason)
    session.add(challenge)
    session.flush()
    session.add_all(ChallengeTask(challenge_id=challenge.id, position=i, instruction=task)
                    for i, task in enumerate(content.tasks, 1))
    session.commit()


def latest_challenge(session: Session, step_ids: tuple[int, ...]):
    challenge = session.scalar(select(PracticeChallenge).where(
        PracticeChallenge.step_id.in_(step_ids)).order_by(
            PracticeChallenge.created_at.desc(), PracticeChallenge.id.desc()).limit(1))
    if challenge is None:
        return None
    tasks = challenge_tasks(session, challenge.id)
    return challenge, tasks


def challenge_history(session: Session, step_ids: tuple[int, ...]) -> tuple[PracticeChallenge, ...]:
    return tuple(session.scalars(select(PracticeChallenge).where(
        PracticeChallenge.step_id.in_(step_ids)).order_by(
            PracticeChallenge.created_at.desc(), PracticeChallenge.id.desc())))


def challenge_tasks(session: Session, challenge_id: int) -> tuple[str, ...]:
    return tuple(session.scalars(select(ChallengeTask.instruction).where(
        ChallengeTask.challenge_id == challenge_id).order_by(ChallengeTask.position)))
