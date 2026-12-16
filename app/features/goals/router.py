from dataclasses import dataclass

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.core.templates import templates
from app.features.goals.service import list_goals

@dataclass(frozen=True)
class GoalSelection:
    learner_id: int
    active_goal_id: int


def get_goal_selection() -> GoalSelection:
    """Application composition binds the learner's current selection."""
    raise RuntimeError("Goal selection dependency has not been configured")


router = APIRouter()


@router.get("/goals", name="goals")
def goals(
    request: Request,
    session: Session = Depends(get_database_session),
    selection: GoalSelection = Depends(get_goal_selection),
) -> Response:
    return templates.TemplateResponse(
        request=request,
        name="goals/list.html",
        context={
            "saved_goals": list_goals(session, selection.learner_id),
            "active_goal_id": selection.active_goal_id,
        },
    )
