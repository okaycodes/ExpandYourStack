from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.progress.responses import (
    CompletionSource,
    completion_response,
    learning_path_response,
)
from app.features.progress.service import complete_requirement
from app.features.skill_catalog import SkillGraph, get_skill_graph

router = APIRouter()


@router.get("/learning-path", name="learning_path")
def learning_path_page(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return learning_path_response(request, session, graph, full_path=True)


@router.get("/progress/path", name="learning_path_fragment")
def learning_path_fragment(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return learning_path_response(request, session, graph, full_path=False)


@router.post("/progress/{skill_id}", name="complete_requirement")
def complete_requirement_action(
    skill_id: int,
    request: Request,
    full_path: bool = Form(False),
    expanded: bool = Form(False),
    query: str = Form("", alias="q"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    source = CompletionSource(full_path=full_path, expanded=expanded, query=query)
    request.state.completion_source = source
    skill = complete_requirement(session, graph, skill_id)
    return completion_response(request, session, graph, source, skill.name)
