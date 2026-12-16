from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.core.htmx import is_htmx_request
from app.core.templates import templates
from app.features.dashboard.service import get_dashboard_view
from app.features.gap_analysis.service import NO_MATCH_NOTICE
from app.features.skill_catalog import SkillGraph, get_skill_graph

router = APIRouter()


@router.get("/", name="dashboard")
def dashboard(
    request: Request,
    notice: str | None = None,
    selected: int | None = None,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    view = get_dashboard_view(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="dashboard/dashboard.html",
        context={
            "profile": view.profile,
            "metrics": view.metrics,
            "goal_requirements": view.goal_requirements,
            "learning_path": view.learning_path,
            "selected": selected,
            "goal_skill_ids": view.goal_requirements.goal_skill_ids,
            "search_query": "",
            "search_results": (),
            "goal_saved": notice in {"goal-saved", "goal-no-match"},
            "goal_notice": NO_MATCH_NOTICE if notice == "goal-no-match" else None,
            "invalid_goal": notice == "invalid-goal",
            "requirement_notice": NO_MATCH_NOTICE if notice == "no-match" else None,
        },
    )


@router.get("/dashboard/overview", name="dashboard_overview")
def dashboard_overview(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    headers = {"Vary": "HX-Request"}
    if not is_htmx_request(request):
        return RedirectResponse(url="/", status_code=303, headers=headers)

    view = get_dashboard_view(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="dashboard/overview.html",
        headers=headers,
        context={"profile": view.profile, "metrics": view.metrics},
    )
