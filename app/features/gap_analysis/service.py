import re
from dataclasses import dataclass
from enum import StrEnum

from sqlalchemy.orm import Session

from app.features.agent import (
    GoalSkillSuggestionError,
    suggest_goal_skill_ids,
)
from app.features.agent.providers.goal_skills import GoalSkillSuggestionProvider
from app.features.gap_analysis.errors import UnknownGoalSkillError
from app.features.gap_analysis.models import GoalRequirementSet, GoalSkill
from app.features.gap_analysis.repository import (
    get_goal_requirement_set,
    save_goal_requirement_set,
)
from app.features.learning_paths.service import reconcile_learning_path
from app.features.skill_catalog import Skill, SkillGraph
from app.features.skill_profile.service import (
    LearnerProfileView,
    get_learner_profile_view,
    is_demo_goal,
)

NO_MATCH_NOTICE = (
    "No catalog skills matched this goal. This goal starts with empty requirements; "
    "you can add skills manually."
)

DEMO_GOAL_SKILLS = (
    "Python",
    "API",
    "REST API",
    "FastAPI",
    "SQL",
    "SQLite",
    "Docker",
    "Automation Testing",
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

    def selection(
        self, selected_id: int | None, active_id: int | None
    ) -> GoalRequirementItem | None:
        by_id = {item.skill.id: item for item in self.skills}
        if selected_id is not None and selected_id in by_id:
            return by_id[selected_id]
        return by_id.get(active_id) if active_id is not None else None

    @property
    def children_by_parent(self) -> dict[int | None, list[GoalRequirementItem]]:
        """Group requirements by immediate prerequisite, with roots under None."""
        children: dict[int | None, list[GoalRequirementItem]] = {}
        for item in self.skills:
            parent = item.prerequisite.id if item.prerequisite else None
            children.setdefault(parent, []).append(item)
        return children

    @property
    def held_count(self) -> int:
        return sum(item.status is GoalRequirementStatus.HELD for item in self.skills)

    @property
    def goal_skill_ids(self) -> frozenset[int]:
        return frozenset(
            item.skill.id for item in self.skills if item.is_goal_skill
        )


@dataclass(frozen=True)
class PreparedGoalRequirements:
    skill_ids: tuple[int, ...]
    notice: str | None


def ensure_demo_goal_requirements(
    session: Session, graph: SkillGraph, goal_id: int
) -> None:
    if get_goal_requirement_set(session, goal_id) is not None:
        return

    requirement_set = GoalRequirementSet(
        goal_id=goal_id,
        goal_skills=[
            GoalSkill(
                goal_id=goal_id,
                skill_id=graph.get_skill_by_name(name).id,
            )
            for name in DEMO_GOAL_SKILLS
        ],
    )
    _save_requirements_and_path(session, graph, requirement_set)


def prepare_goal_requirements(
    previous_goal: str,
    goal: str,
    graph: SkillGraph,
    provider: GoalSkillSuggestionProvider,
) -> PreparedGoalRequirements | None:
    if previous_goal == goal:
        return None

    catalog = graph.all_skills()
    catalog_skill_ids = {skill.id for skill in catalog}
    notice = None
    try:
        skill_ids = suggest_goal_skill_ids(goal, catalog, provider)
        if any(skill_id not in catalog_skill_ids for skill_id in skill_ids):
            raise GoalSkillSuggestionError(
                "The provider suggested skills outside the catalog"
            )
    except GoalSkillSuggestionError:
        skill_ids = _fallback_goal_skill_ids(goal, graph)
        if not skill_ids:
            notice = NO_MATCH_NOTICE

    return PreparedGoalRequirements(tuple(skill_ids), notice)


def save_prepared_goal_requirements(
    session: Session,
    graph: SkillGraph,
    goal_id: int,
    prepared: PreparedGoalRequirements,
    *,
    commit: bool = True,
) -> str | None:
    requirement_set = get_goal_requirement_set(session, goal_id)
    if requirement_set is None:
        requirement_set = GoalRequirementSet(goal_id=goal_id, goal_skills=[])
    requirement_set.goal_skills = [
        GoalSkill(goal_id=goal_id, skill_id=skill_id)
        for skill_id in prepared.skill_ids
    ]
    _save_requirements_and_path(session, graph, requirement_set, commit=commit)
    return prepared.notice


def _fallback_goal_skill_ids(goal: str, graph: SkillGraph) -> list[int]:
    if is_demo_goal(goal):
        return [graph.get_skill_by_name(name).id for name in DEMO_GOAL_SKILLS]

    normalized_goal = goal.casefold()
    return [
        skill.id
        for skill in graph.all_skills()
        if re.search(
            rf"(?<!\w){re.escape(skill.name.casefold())}(?!\w)", normalized_goal
        )
    ]


def get_goal_requirement_graph(
    session: Session,
    graph: SkillGraph,
    goal_id: int,
    held_skill_ids: set[int],
) -> GoalRequirementGraph:
    requirement_set = _get_requirement_set(session, goal_id)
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


def get_goal_requirement_graph_for_profile(
    session: Session,
    graph: SkillGraph,
    profile: LearnerProfileView,
) -> GoalRequirementGraph:
    held_skill_ids = {item.skill.id for item in profile.skills}
    return get_goal_requirement_graph(
        session, graph, profile.active_goal_id, held_skill_ids
    )


@dataclass(frozen=True)
class GapAnalysisView:
    profile: LearnerProfileView
    requirements: GoalRequirementGraph
    search_results: tuple[Skill, ...]


def get_gap_analysis_view(
    session: Session, graph: SkillGraph, query: str
) -> GapAnalysisView:
    profile = get_learner_profile_view(session, graph)
    return GapAnalysisView(
        profile=profile,
        requirements=get_goal_requirement_graph_for_profile(session, graph, profile),
        search_results=graph.search(query),
    )


def add_goal_skill(
    session: Session,
    graph: SkillGraph,
    skill_id: int,
) -> None:
    _require_goal_skill(graph, skill_id)
    profile = get_learner_profile_view(session, graph)
    requirement_set = _get_requirement_set(session, profile.active_goal_id)
    if any(
        goal_skill.skill_id == skill_id
        for goal_skill in requirement_set.goal_skills
    ):
        return
    requirement_set.goal_skills.append(
        GoalSkill(goal_id=profile.active_goal_id, skill_id=skill_id)
    )
    _save_requirements_and_path(session, graph, requirement_set)


def remove_goal_skill(
    session: Session,
    graph: SkillGraph,
    skill_id: int,
) -> None:
    _require_goal_skill(graph, skill_id)
    profile = get_learner_profile_view(session, graph)
    requirement_set = _get_requirement_set(session, profile.active_goal_id)
    requirement_set.goal_skills = [
        goal_skill
        for goal_skill in requirement_set.goal_skills
        if goal_skill.skill_id != skill_id
    ]
    _save_requirements_and_path(session, graph, requirement_set)


def _require_goal_skill(graph: SkillGraph, skill_id: int) -> Skill:
    try:
        return graph.get_skill(skill_id)
    except KeyError as error:
        raise UnknownGoalSkillError(
            f"Skill {skill_id} is not in the catalog"
        ) from error


def _get_requirement_set(
    session: Session, goal_id: int
) -> GoalRequirementSet:
    requirement_set = get_goal_requirement_set(session, goal_id)
    if requirement_set is None:
        raise RuntimeError("The demo goal requirements have not been initialized")
    return requirement_set


def _save_requirements_and_path(
    session: Session, graph: SkillGraph, requirement_set: GoalRequirementSet,
    *, commit: bool = True,
) -> None:
    try:
        save_goal_requirement_set(session, requirement_set, commit=False)
        required = get_goal_requirement_graph(session, graph, requirement_set.goal_id, set())
        reconcile_learning_path(session, requirement_set.goal_id, (item.skill.id for item in required.skills))
        if commit:
            session.commit()
    except Exception:
        session.rollback()
        raise
