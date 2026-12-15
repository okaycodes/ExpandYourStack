from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.core.htmx import is_htmx_request, trigger_after_swap
from app.core.templates import templates
from app.features.gap_analysis.service import (
    add_goal_skill as add_requirement_skill,
    get_goal_requirement_graph_for_profile,
    remove_goal_skill as remove_requirement_skill,
)
from app.features.skill_catalog import SkillGraph, get_skill_graph
from app.features.skill_profile.service import get_learner_profile_view

router = APIRouter()


def render_goal_requirements(
    request: Request,
    session: Session,
    graph: SkillGraph,
    query: str = "",
    requirement_notice: str | None = None,
):
    profile = get_learner_profile_view(session, graph)
    goal_requirements = get_goal_requirement_graph_for_profile(
        session, graph, profile
    )
    return templates.TemplateResponse(
        request=request,
        name="gap_analysis/goal_requirements.html",
        context={
            "goal_requirements": goal_requirements,
            "search_query": query,
            "search_results": graph.search(query),
            "goal_skill_ids": goal_requirements.goal_skill_ids,
            "requirement_notice": requirement_notice,
        },
    )


@router.get("/skills/search", name="search_goal_skills")
def search_goal_skills(
    request: Request,
    query: str = Query(default="", alias="q"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    return render_goal_requirements(request, session, graph, query)


@router.get("/goal/requirements", name="goal_requirements_fragment")
def goal_requirements_fragment(
    request: Request,
    requirement_notice: str | None = Query(default=None, alias="notice"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return render_goal_requirements(
        request, session, graph, requirement_notice=requirement_notice
    )


@router.post("/goal/skills", name="add_goal_skill")
def add_goal_skill(
    request: Request,
    skill_id: int = Form(),
    query: str = Form(default="", alias="q"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    profile = get_learner_profile_view(session, graph)
    add_requirement_skill(session, graph, profile.id, skill_id)
    if is_htmx_request(request):
        response = render_goal_requirements(request, session, graph, query)
        return trigger_after_swap(response, "goalRequirementsChanged")
    return RedirectResponse(url="/", status_code=303)


@router.post(
    "/goal/skills/{skill_id}", name="remove_goal_skill_form", include_in_schema=False
)
@router.delete("/goal/skills/{skill_id}", name="remove_goal_skill")
def remove_goal_skill(
    skill_id: int,
    request: Request,
    query: str = Form(default="", alias="q"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    profile = get_learner_profile_view(session, graph)
    remove_requirement_skill(session, graph, profile.id, skill_id)
    if is_htmx_request(request):
        response = render_goal_requirements(request, session, graph, query)
        return trigger_after_swap(response, "goalRequirementsChanged")
    if request.method == "POST":
        return RedirectResponse(url="/", status_code=303)
    return render_goal_requirements(request, session, graph, query)


