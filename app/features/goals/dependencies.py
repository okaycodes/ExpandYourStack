from collections.abc import Callable
from functools import partial
from typing import Any, Protocol

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.agent import (
    GoalSkillSuggestionProvider,
    get_goal_skill_suggestion_provider,
)
from app.features.goals.schemas import GoalActivator, GoalCreator, GoalSelection
from app.features.skill_catalog import SkillGraph, get_skill_graph


class _ProfileSelection(Protocol):
    @property
    def id(self) -> int: ...

    @property
    def active_goal_id(self) -> int: ...


class _RequirementPreparer(Protocol):
    def __call__(
        self,
        previous_goal: str,
        goal: str,
    ) -> Any | None: ...


class _RequirementInitializer(Protocol):
    def __call__(self, goal_id: int, prepared: Any) -> str | None: ...


_ProfileReader = Callable[[Session, SkillGraph], _ProfileSelection]
_GoalSaver = Callable[
    [Session, SkillGraph, str, _RequirementPreparer, _RequirementInitializer],
    tuple[_ProfileSelection, str | None],
]


def get_goal_selection(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> GoalSelection:
    read_profile: _ProfileReader = request.app.state.goal_profile_reader
    profile = read_profile(session, graph)
    return GoalSelection(profile.id, profile.active_goal_id)


def get_goal_creator(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
    provider: GoalSkillSuggestionProvider = Depends(get_goal_skill_suggestion_provider),
) -> GoalCreator:
    save_goal: _GoalSaver = request.app.state.goal_profile_saver
    prepare: _RequirementPreparer = partial(
        request.app.state.goal_requirement_preparer,
        graph=graph,
        provider=provider,
    )
    initialize: _RequirementInitializer = partial(
        request.app.state.goal_requirements_initializer,
        session,
        graph,
        commit=False,
    )

    def create(description: str) -> tuple[int, str | None]:
        profile, notice = save_goal(
            session,
            graph,
            description,
            prepare,
            initialize,
        )
        return profile.active_goal_id, notice

    return create


def get_goal_activator(
    request: Request,
    session: Session = Depends(get_database_session),
) -> GoalActivator:
    activate: Callable[[Session, int], None] = request.app.state.goal_profile_activator
    return partial(activate, session)
