from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.core.htmx import is_htmx_request, trigger_after_swap
from app.core.templates import templates
from app.features.progress.service import (
    complete_requirement,
    get_current_learning_path,
)
from app.features.skill_catalog import SkillGraph, get_skill_graph

router = APIRouter()


def render_learning_path(request: Request, session: Session, graph: SkillGraph):
    learning_path = get_current_learning_path(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="progress/learning_path.html",
        context={"learning_path": learning_path},
    )


@router.get("/progress/path", name="learning_path_fragment")
def learning_path_fragment(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return render_learning_path(request, session, graph)


@router.post("/progress/{skill_id}", name="complete_requirement")
def complete_requirement_action(
    skill_id: int,
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    complete_requirement(session, graph, skill_id)
    if is_htmx_request(request):
        response = render_learning_path(request, session, graph)
        return trigger_after_swap(response, "progressChanged")
    return RedirectResponse(url="/", status_code=303)
