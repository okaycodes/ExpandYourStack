from fastapi import Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.htmx import is_htmx_request
from app.core.templates import templates
from app.features.agent.practice import get_latest_practice
from app.features.agent.schemas import HistoryContext
from app.features.progress import get_current_learning_path
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view


def learning_coach_response(
    request: Request, session: Session, graph: SkillGraph, *, practice_error: str | None = None, dedicated: bool = False, hide_practice: bool = False
) -> Response:
    preview = is_htmx_request(request) and (request.headers.get("HX-Target") == "coach-preview" or request.method == "POST")
    profile = get_learner_profile_view(session, graph)
    history_context: HistoryContext = {}
    if (request.url.path == "/ai-learning-coach" and not preview) or dedicated:
        from app.features.agent.history import read_history
        from app.features.agent.errors import PracticeError
        from sqlalchemy.exc import SQLAlchemyError
        try:
            history_context = read_history(session, graph, profile,
                request.query_params.get("goal_id"), request.query_params.get("skill_id"),
                request.query_params.get("challenge_id"))
        except (PracticeError, SQLAlchemyError) as error:
            history_context = {"history": [], "practice": None}
            practice_error = str(error) if isinstance(error, PracticeError) else "Could not load practice history. Reload Coach and try again."
    if hide_practice or request.query_params.get("practice_changed"):
        history_context.update(practice=None, history=[])
    return templates.TemplateResponse(
        request=request,
        name="agent/recommendation.html" if preview else "agent/coach.html",
        headers={"Vary": "HX-Request, HX-Target, HX-History-Restore-Request"},
        context={
            "learning_path": get_current_learning_path(session, graph, profile=profile),
            "goal": profile.goal,
            "dedicated": dedicated,
            "practice": None if history_context or hide_practice or request.query_params.get("practice_changed") else get_latest_practice(session, profile.active_goal_id, graph),
            **history_context,
            "practice_error": practice_error or request.query_params.get("practice_error"),
        },
    )


async def practice_response(request: Request, session: Session, graph: SkillGraph, return_to: str, provider) -> Response:
    from fastapi.responses import RedirectResponse
    from app.features.agent.practice import create_practice
    from app.features.agent.errors import PracticeError
    error = None
    changed = False
    try:
        changed = await create_practice(session, graph, provider)
    except PracticeError as failure:
        error = str(failure)
    if is_htmx_request(request):
        return learning_coach_response(request, session, graph, practice_error=error, dedicated=return_to != "/", hide_practice=changed)
    from urllib.parse import urlencode
    destination = "/" if return_to == "/" else "/ai-learning-coach"
    if changed:
        destination += "?practice_changed=1"
    if error:
        destination += "?" + urlencode({"practice_error": error})
    return RedirectResponse(destination, status_code=303)
