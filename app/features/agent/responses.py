from fastapi import Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.htmx import is_htmx_request
from app.core.templates import templates
from app.features.progress import get_current_learning_path
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view


def learning_coach_response(
    request: Request, session: Session, graph: SkillGraph
) -> Response:
    preview = is_htmx_request(request) and request.headers.get("HX-Target") == "coach-preview"
    profile = get_learner_profile_view(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="agent/recommendation.html" if preview else "agent/coach.html",
        headers={"Vary": "HX-Request, HX-Target, HX-History-Restore-Request"},
        context={
            "learning_path": get_current_learning_path(session, graph, profile=profile),
            "goal": profile.goal,
        },
    )
