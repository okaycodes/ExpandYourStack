from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import database_session, get_database_session
from app.core.htmx import is_htmx_request, trigger_after_swap
from app.core.templates import templates
from app.features.agent import (
    GoalSkillSuggestionProvider,
    get_goal_skill_suggestion_provider,
)
from app.features.gap_analysis.service import (
    NO_MATCH_NOTICE,
    get_goal_requirement_graph_for_profile,
    refresh_goal_skills_on_goal_change,
)
from app.features.progress import build_learning_path_view
from app.features.skill_catalog import SkillGraph, get_skill_graph
from app.features.skill_profile.dependencies import get_skill_entries
from app.features.skill_profile.errors import ProfileError
from app.features.skill_profile.schemas import Proficiency, SkillEntry
from app.features.skill_profile.service import (
    LearnerProfileView,
    add_skill as add_profile_skill,
    get_learner_profile_view,
    remove_skill as remove_profile_skill,
    save_profile,
)

router = APIRouter()


def render_dashboard(
    request: Request,
    profile: LearnerProfileView,
    graph: SkillGraph,
    session: Session,
    requirement_notice: str | None = None,
):
    goal_requirements = get_goal_requirement_graph_for_profile(
        session, graph, profile
    )
    learning_path = build_learning_path_view(profile, goal_requirements)
    return templates.TemplateResponse(
        request=request,
        name="skill_profile/dashboard.html",
        context={
            "profile": profile,
            "goal_requirements": goal_requirements,
            "search_query": "",
            "search_results": (),
            "goal_skill_ids": goal_requirements.goal_skill_ids,
            "requirement_notice": requirement_notice,
            "learning_path": learning_path,
        },
    )


def render_profile(
    request: Request,
    profile: LearnerProfileView,
    graph: SkillGraph,
    notice: str | None = None,
    *,
    panel: bool = True,
    error: str | None = None,
):
    messages = {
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
            "goal": getattr(request.state, "draft_goal", profile.goal) if error else profile.goal,
            "draft_skills": getattr(request.state, "draft_skills", {}) if error else {},
            "proficiency_levels": list(Proficiency),
            "catalog_skills": graph.all_skills(),
            "notice": messages.get(notice) if notice is not None else None,
            "error": error,
        },
    )


def profile_error_response(request: Request, error: Exception) -> Response:
    if not isinstance(error, ProfileError):
        raise error

    if is_htmx_request(request) or "text/html" not in request.headers.get("accept", ""):
        return JSONResponse({"detail": str(error)}, status_code=error.status_code)

    graph = get_skill_graph(request)
    with database_session(request) as session:
        profile = get_learner_profile_view(session, graph)
    return render_profile(request, profile, graph, panel=False, error=str(error))


@router.get("/", name="dashboard")
def dashboard(
    request: Request,
    notice: str | None = None,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = get_learner_profile_view(session, graph)
    requirement_notice = NO_MATCH_NOTICE if notice == "no-match" else None
    return render_dashboard(request, profile, graph, session, requirement_notice)


@router.get("/profile", name="my_profile")
def my_profile(
    request: Request,
    notice: str | None = None,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    profile = get_learner_profile_view(session, graph)
    panel = is_htmx_request(request) and request.headers.get("HX-Target") == "profile"
    return render_profile(request, profile, graph, notice, panel=panel)


@router.post("/profile", name="update_profile_form", include_in_schema=False)
@router.put("/profile", name="update_profile")
def update_profile(
    request: Request,
    goal: str = Form(),
    skills: list[SkillEntry] = Depends(get_skill_entries),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
    suggestion_provider: GoalSkillSuggestionProvider = Depends(
        get_goal_skill_suggestion_provider
    ),
) -> Response:
    previous_profile = get_learner_profile_view(session, graph)
    profile = save_profile(session, graph, goal, skills)
    requirement_notice = refresh_goal_skills_on_goal_change(
        session,
        graph,
        profile.id,
        previous_profile.goal,
        profile.goal,
        suggestion_provider,
    )
    notice = "no-match" if requirement_notice else "saved"
    if is_htmx_request(request):
        response = render_profile(request, profile, graph, notice)
        detail = (
            {"requirementNotice": requirement_notice}
            if requirement_notice
            else None
        )
        return trigger_after_swap(response, "profileChanged", detail)
    if request.method == "POST":
        return RedirectResponse(url=f"/profile?notice={notice}", status_code=303)
    return render_dashboard(request, profile, graph, session, requirement_notice)


@router.post("/profile/skills", name="add_skill")
def add_skill(
    request: Request,
    skill_id: int = Form(),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = add_profile_skill(session, graph, skill_id)
    if is_htmx_request(request):
        response = render_profile(request, profile, graph, "added")
        return trigger_after_swap(response, "profileChanged")
    return RedirectResponse(url="/profile?notice=added", status_code=303)


@router.post(
    "/profile/skills/{skill_id}", name="remove_skill_form", include_in_schema=False
)
@router.delete("/profile/skills/{skill_id}", name="remove_skill")
def remove_skill(
    skill_id: int,
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = remove_profile_skill(session, graph, skill_id)
    if is_htmx_request(request):
        response = render_profile(request, profile, graph, "removed")
        return trigger_after_swap(response, "profileChanged")
    if request.method == "POST":
        return RedirectResponse(url="/profile?notice=removed", status_code=303)
    return render_dashboard(request, profile, graph, session)
