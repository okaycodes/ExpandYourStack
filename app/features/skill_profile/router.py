from functools import partial

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.core.htmx import is_htmx_request
from app.features.agent import (
    GoalSkillSuggestionProvider,
    get_goal_skill_suggestion_provider,
)
from app.features.gap_analysis.service import (
    prepare_goal_requirements,
    save_prepared_goal_requirements,
)
from app.features.skill_catalog import SkillGraph, get_skill_graph
from app.features.skill_profile.dependencies import (
    get_edited_skill,
    get_new_skill,
    get_skill_entries,
)
from app.features.skill_profile.responses import (
    goal_changed_response,
    profile_changed_response,
    render_profile,
)
from app.features.skill_profile.schemas import SkillEntry, skill_form_docs
from app.features.skill_profile.service import (
    add_skill_entry,
    edit_skill as edit_profile_skill,
    get_learner_profile_view,
    remove_skill as remove_profile_skill,
    save_goal_change,
)

router = APIRouter()


@router.get("/profile", name="my_profile")
def my_profile(
    request: Request,
    notice: str | None = None,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    profile = get_learner_profile_view(session, graph)
    panel = is_htmx_request(request) and request.headers.get("HX-Target") == "profile"
    return render_profile(request, session, profile, graph, notice, panel=panel)


@router.post("/profile", name="update_profile_form", include_in_schema=False)
@router.put("/profile", name="update_profile")
def update_profile(
    request: Request,
    goal: str = Form(),
    skills: list[SkillEntry] = Depends(get_skill_entries),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
    suggestion_provider: GoalSkillSuggestionProvider = Depends(
        get_goal_skill_suggestion_provider
    ),
) -> Response:
    profile, requirement_notice = save_goal_change(
        session, graph, goal,
        partial(prepare_goal_requirements, graph=graph, provider=suggestion_provider),
        partial(save_prepared_goal_requirements, session, graph, commit=False),
        skills,
    )
    notice = "no-match" if requirement_notice else "saved"
    return profile_changed_response(request, session, profile, graph, notice, requirement_notice)


@router.post("/profile/goal", name="update_goal")
def update_goal(
    request: Request,
    goal: str = Form(""),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
    suggestion_provider: GoalSkillSuggestionProvider = Depends(
        get_goal_skill_suggestion_provider
    ),
) -> Response:
    request.state.draft_goal = goal
    _, requirement_notice = save_goal_change(
        session, graph, goal,
        partial(prepare_goal_requirements, graph=graph, provider=suggestion_provider),
        partial(save_prepared_goal_requirements, session, graph, commit=False),
    )
    return goal_changed_response(request, requirement_notice)


@router.post("/profile/skills", name="add_skill", openapi_extra=skill_form_docs(adding=True))
def add_skill(
    request: Request,
    entry: SkillEntry = Depends(get_new_skill),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    profile = add_skill_entry(session, graph, entry)
    return profile_changed_response(request, session, profile, graph, "added")


@router.post(
    "/profile/skills/{skill_id}/edit", name="edit_skill_form", include_in_schema=False
)
@router.put(
    "/profile/skills/{skill_id}", name="edit_skill", openapi_extra=skill_form_docs(adding=False)
)
def edit_skill(
    request: Request,
    entry: SkillEntry = Depends(get_edited_skill),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    profile = edit_profile_skill(session, graph, entry)
    return profile_changed_response(request, session, profile, graph, "updated")


@router.post(
    "/profile/skills/{skill_id}", name="remove_skill_form", include_in_schema=False
)
@router.delete("/profile/skills/{skill_id}", name="remove_skill")
def remove_skill(
    skill_id: int,
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    profile = remove_profile_skill(session, graph, skill_id)
    return profile_changed_response(request, session, profile, graph, "removed")
