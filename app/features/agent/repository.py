from sqlalchemy import select
from sqlalchemy.orm import Session
from app.features.agent.models import PracticeChallenge, ChallengeTask
from app.features.agent.schemas import PracticeContent, TaskView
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


def challenge_history(session: Session, step_ids: tuple[int, ...]) -> tuple[PracticeChallenge, ...]:
    return tuple(session.scalars(select(PracticeChallenge).where(
        PracticeChallenge.step_id.in_(step_ids)).order_by(
            PracticeChallenge.created_at.desc(), PracticeChallenge.id.desc())))


def challenge_tasks(session: Session, challenge_id: int) -> tuple[TaskView, ...]:
    tasks = session.scalars(select(ChallengeTask).where(
        ChallengeTask.challenge_id == challenge_id).order_by(ChallengeTask.position))
    return tuple(TaskView(task.id, task.instruction, task.done) for task in tasks)


def get_challenge(session: Session, challenge_id: int) -> PracticeChallenge | None:
    return session.get(PracticeChallenge, challenge_id)


def get_challenge_task(session: Session, challenge_id: int, task_id: int) -> ChallengeTask | None:
    return session.scalar(select(ChallengeTask).where(
        ChallengeTask.id == task_id, ChallengeTask.challenge_id == challenge_id))


def save_task_completion(session: Session, task: ChallengeTask, done: bool) -> None:
    task.done = done
    session.commit()
