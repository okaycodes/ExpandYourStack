from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.agent.responses import learning_coach_response
from app.features.skill_catalog import SkillGraph, get_skill_graph

router = APIRouter()


@router.get("/ai-learning-coach", name="learning_coach")
def learning_coach(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return learning_coach_response(request, session, graph)
