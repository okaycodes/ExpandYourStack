from dataclasses import dataclass
from enum import StrEnum

from sqlalchemy.orm import Session

from app.features.gap_analysis.errors import UnknownGoalSkillError
from app.features.gap_analysis.models import GoalRequirementSet, GoalSkill
from app.features.gap_analysis.repository import (
    get_goal_requirement_set,
    save_goal_requirement_set,
)
from app.features.skill_catalog import Skill, SkillGraph

DEMO_GOAL_SKILLS = (
    "Python",
    "API",
    "REST API",
    "FastAPI",
    "SQL",
    "SQLite",
    "Docker",
)


class GoalRequirementStatus(StrEnum):
    HELD = "Held"
    MISSING = "Missing"


@dataclass(frozen=True)
class GoalRequirementItem:
    skill: Skill
    is_goal_skill: bool
    status: GoalRequirementStatus
    prerequisite: Skill | None


@dataclass(frozen=True)
class GoalRequirementGraph:
    skills: tuple[GoalRequirementItem, ...]


def ensure_demo_goal_requirements(
    session: Session, graph: SkillGraph, learner_profile_id: int
) -> None:
    if get_goal_requirement_set(session, learner_profile_id) is not None:
        return

    requirement_set = GoalRequirementSet(
        learner_profile_id=learner_profile_id,
        goal_skills=[
            GoalSkill(
                learner_profile_id=learner_profile_id,
                skill_id=graph.get_skill_by_name(name).id,
            )
            for name in DEMO_GOAL_SKILLS
        ],
    )
    save_goal_requirement_set(session, requirement_set)


def get_goal_requirement_graph(
    session: Session,
    graph: SkillGraph,
    learner_profile_id: int,
    held_skill_ids: set[int],
) -> GoalRequirementGraph:
    requirement_set = _get_requirement_set(session, learner_profile_id)
    goal_skill_ids = {goal_skill.skill_id for goal_skill in requirement_set.goal_skills}
    required_skills: dict[int, Skill] = {}
    for skill_id in goal_skill_ids:
        required_skills[skill_id] = graph.get_skill(skill_id)
        for ancestor in graph.ancestors(skill_id):
            required_skills[ancestor.id] = ancestor

    items = tuple(
        GoalRequirementItem(
            skill=skill,
            is_goal_skill=skill_id in goal_skill_ids,
            status=(
                GoalRequirementStatus.HELD
                if skill_id in held_skill_ids
                else GoalRequirementStatus.MISSING
            ),
            prerequisite=(
                graph.get_skill(skill.parent_id)
                if skill.parent_id in required_skills
                else None
            ),
        )
        for skill_id, skill in sorted(
            required_skills.items(), key=lambda item: item[1].name.casefold()
        )
    )
    return GoalRequirementGraph(skills=items)


def add_goal_skill(
    session: Session,
    graph: SkillGraph,
    learner_profile_id: int,
    skill_id: int,
) -> None:
    _require_goal_skill(graph, skill_id)
    requirement_set = _get_requirement_set(session, learner_profile_id)
    if any(
        goal_skill.skill_id == skill_id
        for goal_skill in requirement_set.goal_skills
    ):
        return
    requirement_set.goal_skills.append(
        GoalSkill(learner_profile_id=learner_profile_id, skill_id=skill_id)
    )
    save_goal_requirement_set(session, requirement_set)


def remove_goal_skill(
    session: Session,
    graph: SkillGraph,
    learner_profile_id: int,
    skill_id: int,
) -> None:
    _require_goal_skill(graph, skill_id)
    requirement_set = _get_requirement_set(session, learner_profile_id)
    requirement_set.goal_skills = [
        goal_skill
        for goal_skill in requirement_set.goal_skills
        if goal_skill.skill_id != skill_id
    ]
    save_goal_requirement_set(session, requirement_set)


def _require_goal_skill(graph: SkillGraph, skill_id: int) -> Skill:
    try:
        return graph.get_skill(skill_id)
    except KeyError as error:
        raise UnknownGoalSkillError(
            f"Skill {skill_id} is not in the catalog"
        ) from error


def _get_requirement_set(
    session: Session, learner_profile_id: int
) -> GoalRequirementSet:
    requirement_set = get_goal_requirement_set(session, learner_profile_id)
    if requirement_set is None:
        raise RuntimeError("The demo goal requirements have not been initialized")
    return requirement_set
