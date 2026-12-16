from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.core.htmx import is_htmx_request, trigger_after_swap
from app.core.templates import templates
from app.features.progress.errors import SkillNotRequiredError
from app.features.progress.service import (
    complete_requirement,
    get_current_learning_path,
)
from app.features.skill_catalog import SkillGraph, get_skill_graph

router = APIRouter()


def render_learning_path(
    request: Request,
    session: Session,
    graph: SkillGraph,
    *,
    full_path: bool = False,
    page: bool = False,
    completed_skill: str | None = None,
) -> Response:
    return templates.TemplateResponse(
        request=request,
        name="progress/full_path.html" if page else "progress/learning_path.html",
        headers={"Vary": "HX-Request, HX-Target"},
        context={
            "learning_path": get_current_learning_path(session, graph),
            "full_path": full_path,
            "completed_skill": completed_skill,
        },
    )


@router.get("/learning-path", name="learning_path")
def learning_path_page(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    panel = is_htmx_request(request) and request.headers.get("HX-Target") == "learning-path"
    return render_learning_path(request, session, graph, full_path=True, page=not panel)


@router.get("/progress/path", name="learning_path_fragment")
def learning_path_fragment(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    if not is_htmx_request(request):
        return RedirectResponse(
            url="/learning-path", status_code=303, headers={"Vary": "HX-Request"}
        )
    return render_learning_path(request, session, graph)


@router.post("/progress/{skill_id}", name="complete_requirement")
def complete_requirement_action(
    skill_id: int,
    request: Request,
    full_path: bool = Form(False),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    destination = "/learning-path" if full_path else "/"
    try:
        complete_requirement(session, graph, skill_id)
    except SkillNotRequiredError:
        if is_htmx_request(request) or "text/html" not in request.headers.get("accept", ""):
            raise
        return RedirectResponse(url=f"{destination}?notice=stale-step", status_code=303)

    if is_htmx_request(request):
        response = render_learning_path(
            request,
            session,
            graph,
            full_path=full_path,
            completed_skill=graph.get_skill(skill_id).name,
        )
        return trigger_after_swap(response, "progressChanged")
    return RedirectResponse(url=destination, status_code=303)
