from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.progress.service import complete_requirement
from app.features.skill_catalog import SkillGraph, get_skill_graph

router = APIRouter()


@router.post("/progress/{skill_id}", name="complete_requirement")
def complete_requirement_action(
    skill_id: int,
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    complete_requirement(session, graph, skill_id)
    if request.headers.get("HX-Request") == "true":
        return Response(headers={"HX-Refresh": "true"})
    return RedirectResponse(url="/", status_code=303)
