from collections.abc import Iterable

from sqlalchemy.orm import Session

from app.features.learning_paths.repository import retain_path_steps
from app.features.skill_catalog import Skill
from app.features.learning_paths.schemas import SavedStepContext

_PHASES = {
    "Python": (0, 0),
    "API": (0, 1),
    "REST API": (1, 0),
    "FastAPI": (2, 0),
    "SQL": (3, 0),
    "SQLite": (3, 0),
    "QA": (4, 0),
    "Automation Testing": (4, 0),
    "Docker": (5, 0),
}


def order_learning_path(skills: Iterable[Skill]) -> tuple[Skill, ...]:
    pending = {skill.id: skill for skill in skills}
    ordered: list[Skill] = []
    unclassified_phase = 6

    while pending:
        available = [
            skill
            for skill in pending.values()
            if skill.parent_id not in pending
        ]
        if not available:
            raise ValueError(
                "Learning path requirements contain a prerequisite cycle"
            )

        next_skill = min(
            available,
            key=lambda skill: (
                *_PHASES.get(skill.name, (unclassified_phase, 0)),
                skill.name.casefold(),
            ),
        )
        ordered.append(next_skill)
        del pending[next_skill.id]

    return tuple(ordered)


def reconcile_learning_path(
    session: Session, goal_id: int, required_skill_ids: Iterable[int]
) -> None:
    """Stage identities in the caller's transaction, retaining excluded steps."""
    retain_path_steps(session, goal_id, required_skill_ids)


def get_saved_steps(session: Session, goal_id: int) -> tuple[tuple[int, int], ...]:
    """Return retained (step identity, catalog skill identity) context for a saved goal."""
    from app.features.learning_paths.repository import saved_steps_for_goal
    return saved_steps_for_goal(session, goal_id)


def get_saved_step_context(session: Session, goal_id: int, skill_id: int) -> SavedStepContext | None:
    """Capture retained parent identity without changing requirements or completion."""
    from app.features.learning_paths.repository import saved_step_context
    return saved_step_context(session, goal_id, skill_id)


def saved_step_context_exists(session: Session, original: SavedStepContext) -> bool:
    """Recheck the original relationship, including deletion/recreation identity."""
    return get_saved_step_context(session, original.goal_id, original.skill_id) == original
