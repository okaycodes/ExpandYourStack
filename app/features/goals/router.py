from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.goals.dependencies import get_goal_creator, get_goal_selection
from app.features.goals.responses import goal_created_response, render_goals
from app.features.goals.schemas import GoalCreator, GoalSelection

router = APIRouter()


@router.get("/goals", name="goals")
def goals(
    request: Request,
    session: Session = Depends(get_database_session),
    selection: GoalSelection = Depends(get_goal_selection),
    notice: str | None = None,
) -> Response:
    return render_goals(
        request, session, selection, saved=notice in {"saved", "no-match"}, notice=notice
    )


@router.post("/goals", name="create_learning_goal")
def create_learning_goal(
    request: Request,
    goal: str = Form(""),
    session: Session = Depends(get_database_session),
    selection: GoalSelection = Depends(get_goal_selection),
    create: GoalCreator = Depends(get_goal_creator),
) -> Response:
    request.state.goal_selection = selection
    request.state.draft_goal = goal
    goal_id, notice = create(goal)
    return goal_created_response(
        request, session, GoalSelection(selection.learner_id, goal_id), notice
    )
