from collections.abc import Callable
from dataclasses import dataclass

from app.core.exceptions import ApplicationError


class InvalidGoalReference(ApplicationError):
    status_code = 422


@dataclass(frozen=True)
class GoalSelection:
    learner_id: int
    active_goal_id: int


GoalCreator = Callable[[str], tuple[int, str | None]]

GoalActivator = Callable[[int], None]


def parse_goal_reference(value: str) -> int:
    try:
        goal_id = int(value)
        if not 0 < goal_id <= 2**63 - 1:
            raise ValueError
        return goal_id
    except ValueError as error:
        raise InvalidGoalReference("This saved goal is unavailable. Choose another goal.") from error


class GoalDeletionError(ApplicationError):
    status_code = 422


class GoalDeletionUnavailable(GoalDeletionError):
    status_code = 503
