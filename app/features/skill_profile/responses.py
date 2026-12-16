from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import database_session
from app.core.htmx import is_htmx_request, trigger_after_swap
from app.core.templates import templates
from app.features.dashboard.responses import render_dashboard
from app.features.goals.responses import (
    goal_activation_error_response,
    goal_creation_error_response,
)
from app.features.gap_analysis.service import (
    NO_MATCH_NOTICE,
    get_goal_requirement_graph_for_profile,
)
from app.features.skill_catalog import SkillGraph, get_skill_graph
from app.features.skill_profile.errors import ProfileError
from app.features.skill_profile.schemas import Proficiency
from app.features.skill_profile.service import (
    LearnerProfileView,
    get_learner_profile_view,
    summarize_profile,
)


def render_profile(
    request: Request,
    session: Session,
    profile: LearnerProfileView,
    graph: SkillGraph,
    notice: str | None = None,
    *,
    panel: bool = True,
    error: str | None = None,
):
    summary = summarize_profile(profile)
    held = {item.skill.id for item in profile.skills}
    requirements = get_goal_requirement_graph_for_profile(session, graph, profile)
    messages = {
        "updated": "Skill updated.",
        "saved": "Profile saved.",
        "added": "Skill added.",
        "removed": "Skill removed.",
        "no-match": NO_MATCH_NOTICE,
    }

    return templates.TemplateResponse(
        request=request,
        status_code=422 if error else 200,
        name="skill_profile/profile.html" if panel else "skill_profile/my_profile.html",
        context={
            "profile": profile,
            "required_ids": {item.skill.id for item in requirements.skills},
            "summary": {
                "total": summary.total,
                "intermediate_plus": summary.intermediate_plus,
                "basic": summary.basic,
                "average": f"{summary.average:.1f}" if summary.average is not None else "—",
            },
            "draft": getattr(request.state, "draft", {}) if error else {},
            "open_dialog": getattr(request.state, "open_dialog", None) if error else None,
            "proficiency_levels": list(Proficiency),
            "catalog_skills": [skill for skill in graph.all_skills() if skill.id not in held],
            "notice": messages.get(notice) if notice is not None else None,
            "error": error,
        },
    )


def profile_error_response(request: Request, error: Exception) -> Response:
    if not isinstance(error, ProfileError):
        raise error

    route_name = request.scope["route"].name
    if route_name == "activate_learning_goal":
        return goal_activation_error_response(request, error)
    if route_name == "create_learning_goal":
        return goal_creation_error_response(request, error)

    if is_htmx_request(request) or "text/html" not in request.headers.get("accept", ""):
        return JSONResponse({"detail": str(error)}, status_code=error.status_code)

    if route_name == "update_goal":
        with database_session(request) as session:
            return render_dashboard(
                request,
                session,
                get_skill_graph(request),
                goal_draft=request.state.draft_goal,
                goal_error=str(error),
                status_code=error.status_code,
            )

    graph = get_skill_graph(request)
    with database_session(request) as session:
        profile = get_learner_profile_view(session, graph)
        return render_profile(request, session, profile, graph, panel=False, error=str(error))


def profile_changed_response(
    request: Request,
    session: Session,
    profile: LearnerProfileView,
    graph: SkillGraph,
    notice: str,
    requirement_notice: str | None = None,
) -> Response:
    if is_htmx_request(request):
        response = render_profile(request, session, profile, graph, notice)
        detail = {"requirementNotice": requirement_notice} if requirement_notice else None
        return trigger_after_swap(response, "profileChanged", detail)
    if request.method == "POST":
        return RedirectResponse(url=f"/profile?notice={notice}", status_code=303)
    url = "/?notice=no-match" if requirement_notice else "/"
    return RedirectResponse(url=url, status_code=303)


def goal_changed_response(request: Request, requirement_notice: str | None) -> Response:
    if is_htmx_request(request):
        message = "Goal saved."
        if requirement_notice:
            message += f" {requirement_notice}"
        response = Response(message, media_type="text/plain")
        return trigger_after_swap(response, "profileChanged")
    notice = "goal-no-match" if requirement_notice else "goal-saved"
    return RedirectResponse(url=f"/?notice={notice}", status_code=303)
