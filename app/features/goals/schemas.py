from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class GoalSelection:
    learner_id: int
    active_goal_id: int


GoalCreator = Callable[[str], tuple[int, str | None]]
