from urllib.parse import urlencode

from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.htmx import is_htmx_request, trigger_after_swap
from app.core.templates import templates
from app.features.gap_analysis.errors import UnknownGoalSkillError
from app.features.gap_analysis.service import get_gap_analysis_view
from app.features.progress import build_learning_path_view
from app.features.skill_catalog import SkillGraph

NOTICES = {
    "added": "Goal skill added.",
    "removed": "Goal skill removed.",
    "completed": "Skill marked complete.",
    "invalid": "Choose a skill from the catalog and try again.",
    "stale-step": "This skill is no longer required. Choose another skill.",
}


def render_goal_requirements(
    request: Request,
    session: Session,
    graph: SkillGraph,
    query: str = "",
    requirement_notice: str | None = None,
    *,
    expanded: bool = False,
    selected: int | None = None,
) -> Response:
    view = get_gap_analysis_view(session, graph, query)
    path = build_learning_path_view(view.profile, view.requirements)
    target = request.headers.get("HX-Target") if is_htmx_request(request) else None
    if target == "requirement-graph":
        template = "gap_analysis/graph.html"
    elif expanded and request.method == "GET" and target != "goal-requirements":
        template = "gap_analysis/analysis.html"
    else:
        template = "gap_analysis/goal_requirements.html"
    return templates.TemplateResponse(
        request=request,
        name=template,
        headers={"Vary": "HX-Request, HX-Target"},
        context={
            "expanded": expanded,
            "goal": view.profile.goal,
            "learning_path": path,
            "selected": selected,
            "goal_requirements": view.requirements,
            "available_skills": tuple(
                skill
                for skill in graph.all_skills()
                if skill.id not in view.requirements.goal_skill_ids
            ),
            "search_query": query,
            "search_results": view.search_results,
            "goal_skill_ids": view.requirements.goal_skill_ids,
            "requirement_notice": requirement_notice,
        },
    )


def requirement_changed_response(
    request: Request,
    session: Session,
    graph: SkillGraph,
    query: str,
    *,
    expanded: bool,
    notice: str,
) -> Response:
    if is_htmx_request(request) or request.method == "DELETE":
        response = render_goal_requirements(
            request, session, graph, query, NOTICES[notice], expanded=expanded
        )
        if is_htmx_request(request):
            return trigger_after_swap(response, "goalRequirementsChanged")
        return response
    if expanded:
        params = urlencode({"q": query, "notice": notice})
        return RedirectResponse(url=f"/skill-gap-analysis?{params}", status_code=303)
    return RedirectResponse(url="/", status_code=303)


def unknown_goal_skill_response(request: Request, error: Exception) -> Response:
    if not isinstance(error, UnknownGoalSkillError):
        raise error
    if is_htmx_request(request) or "text/html" not in request.headers.get("accept", ""):
        return JSONResponse({"detail": str(error)}, status_code=error.status_code)
    query = getattr(request.state, "search_query", "")
    params = urlencode({"q": query, "notice": "invalid"})
    return RedirectResponse(url=f"/skill-gap-analysis?{params}", status_code=303)
