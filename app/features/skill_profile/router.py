from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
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
            "proficiency_levels": list(Proficiency),
            "catalog_skills": graph.all_skills(),
            "goal_requirements": goal_requirements,
            "search_query": "",
            "search_results": (),
            "goal_skill_ids": goal_requirements.goal_skill_ids,
            "requirement_notice": requirement_notice,
            "learning_path": learning_path,
        },
    )


def render_profile_panel(
    request: Request, profile: LearnerProfileView, graph: SkillGraph
):
    return templates.TemplateResponse(
        request=request,
        name="skill_profile/profile.html",
        context={
            "profile": profile,
            "proficiency_levels": list(Proficiency),
            "catalog_skills": graph.all_skills(),
        },
    )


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


@router.get("/profile", name="profile_fragment")
def profile_fragment(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    profile = get_learner_profile_view(session, graph)
    return render_profile_panel(request, profile, graph)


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
    if is_htmx_request(request):
        response = render_profile_panel(request, profile, graph)
        detail = (
            {"requirementNotice": requirement_notice}
            if requirement_notice
            else None
        )
        return trigger_after_swap(response, "profileChanged", detail)
    if request.method == "POST":
        url = "/?notice=no-match" if requirement_notice else "/"
        return RedirectResponse(url=url, status_code=303)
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
        response = render_profile_panel(request, profile, graph)
        return trigger_after_swap(response, "profileChanged")
    if request.method == "POST":
        return RedirectResponse(url="/", status_code=303)
    return render_dashboard(request, profile, graph, session)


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
        response = render_profile_panel(request, profile, graph)
        return trigger_after_swap(response, "profileChanged")
    if request.method == "POST":
        return RedirectResponse(url="/", status_code=303)
    return render_dashboard(request, profile, graph, session)
