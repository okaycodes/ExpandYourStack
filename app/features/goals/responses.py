from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import database_session
from app.core.exceptions import ApplicationError
from app.core.htmx import is_htmx_request, trigger_after_swap
from app.core.templates import templates
from app.features.goals.schemas import GoalSelection
from app.features.goals.service import list_goals


def render_goals(
    request: Request,
    session: Session,
    selection: GoalSelection,
    *,
    saved: bool = False,
    notice: str | None = None,
    error: str | None = None,
    draft: str = "",
    status_code: int = 200,
) -> Response:
    return templates.TemplateResponse(
        request=request,
        name="goals/list.html",
        status_code=status_code,
        headers={"Vary": "HX-Request, HX-History-Restore-Request"},
        context={
            "saved_goals": list_goals(session, selection.learner_id),
            "active_goal_id": selection.active_goal_id,
            "saved": saved,
            "no_match": notice == "no-match",
            "error": error,
            "draft": draft,
        },
    )


def goal_created_response(
    request: Request,
    session: Session,
    selection: GoalSelection,
    notice: str | None,
) -> Response:
    notice_key = "no-match" if notice else "saved"
    if not is_htmx_request(request):
        return RedirectResponse(f"/goals?notice={notice_key}", status_code=303)
    response = render_goals(request, session, selection, saved=True, notice=notice_key)
    return trigger_after_swap(response, "profileChanged")


def goal_creation_error_response(request: Request, error: ApplicationError) -> Response:
    if is_htmx_request(request):
        return JSONResponse({"detail": str(error)}, status_code=error.status_code)
    with database_session(request) as session:
        return render_goals(
            request,
            session,
            request.state.goal_selection,
            error=str(error),
            draft=request.state.draft_goal,
            status_code=error.status_code,
        )
