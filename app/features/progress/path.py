from collections.abc import Iterable
from dataclasses import dataclass
from enum import StrEnum

from app.features.skill_catalog import Skill


class LearningPathStatus(StrEnum):
    COMPLETED = "Completed"
    ACTIVE = "Active"
    PENDING = "Pending"


@dataclass(frozen=True)
class LearningPathStep:
    skill: Skill
    status: LearningPathStatus


@dataclass(frozen=True)
class LearningPathView:
    steps: tuple[LearningPathStep, ...]
    is_empty: bool
    is_complete: bool


def derive_learning_path(
    ordered_skills: Iterable[Skill], held_skill_ids: set[int]
) -> LearningPathView:
    steps: list[LearningPathStep] = []
    active_assigned = False

    for skill in ordered_skills:
        if skill.id in held_skill_ids:
            status = LearningPathStatus.COMPLETED
        elif not active_assigned:
            status = LearningPathStatus.ACTIVE
            active_assigned = True
        else:
            status = LearningPathStatus.PENDING
        steps.append(LearningPathStep(skill=skill, status=status))

    return LearningPathView(
        steps=tuple(steps),
        is_empty=not steps,
        is_complete=bool(steps) and all(
            step.status is LearningPathStatus.COMPLETED for step in steps
        ),
    )
