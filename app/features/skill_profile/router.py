from fastapi import APIRouter, Depends, Form, Request
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.core.templates import templates
from app.features.agent import (
    GoalSkillSuggestionProvider,
    get_goal_skill_suggestion_provider,
)
from app.features.gap_analysis.service import (
    get_goal_requirement_graph,
    refresh_goal_skills_on_goal_change,
)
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
    held_skill_ids = {item.skill.id for item in profile.skills}
    goal_requirements = get_goal_requirement_graph(
        session, graph, profile.id, held_skill_ids
    )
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
            "goal_skill_ids": {
                requirement.skill.id
                for requirement in goal_requirements.skills
                if requirement.is_goal_skill
            },
            "requirement_notice": requirement_notice,
        },
    )


@router.get("/", name="dashboard")
def dashboard(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = get_learner_profile_view(session, graph)
    return render_dashboard(request, profile, graph, session)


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
):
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
    return render_dashboard(request, profile, graph, session, requirement_notice)


@router.post("/profile/skills", name="add_skill")
def add_skill(
    request: Request,
    skill_id: int = Form(),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = add_profile_skill(session, graph, skill_id)
    return render_dashboard(request, profile, graph, session)


@router.delete("/profile/skills/{skill_id}", name="remove_skill")
def remove_skill(
    skill_id: int,
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = remove_profile_skill(session, graph, skill_id)
    return render_dashboard(request, profile, graph, session)
