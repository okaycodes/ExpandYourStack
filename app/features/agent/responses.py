from fastapi import Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.htmx import is_htmx_request
from app.core.templates import templates
from app.features.agent.practice import get_latest_practice
from app.features.progress import get_current_learning_path
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view


def learning_coach_response(
    request: Request, session: Session, graph: SkillGraph, *, practice_error: str | None = None, dedicated: bool = False
) -> Response:
    preview = is_htmx_request(request) and (request.headers.get("HX-Target") == "coach-preview" or request.method == "POST")
    profile = get_learner_profile_view(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="agent/recommendation.html" if preview else "agent/coach.html",
        headers={"Vary": "HX-Request, HX-Target, HX-History-Restore-Request"},
        context={
            "learning_path": get_current_learning_path(session, graph, profile=profile),
            "goal": profile.goal,
            "dedicated": dedicated,
            "practice": get_latest_practice(session, profile.active_goal_id, graph),
            "practice_error": practice_error or request.query_params.get("practice_error"),
        },
    )


def practice_response(request: Request, session: Session, graph: SkillGraph, return_to: str) -> Response:
    from fastapi.responses import RedirectResponse
    from app.features.agent.practice import create_local_practice
    from app.features.agent.errors import PracticeError
    error = None
    try:
        create_local_practice(session, graph)
    except PracticeError as failure:
        error = str(failure)
    if is_htmx_request(request):
        return learning_coach_response(request, session, graph, practice_error=error, dedicated=return_to != "/")
    from urllib.parse import urlencode
    destination = "/" if return_to == "/" else "/ai-learning-coach"
    if error:
        destination += "?" + urlencode({"practice_error": error})
    return RedirectResponse(destination, status_code=303)
