from dataclasses import dataclass


@dataclass(frozen=True)
class SavedStepContext:
    goal_id: int
    path_id: int
    step_id: int
    skill_id: int
    incarnation: str
