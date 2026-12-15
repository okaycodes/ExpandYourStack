from fastapi import APIRouter, Depends, Form, Query, Request
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.core.templates import templates
from app.features.gap_analysis.service import (
    add_goal_skill as add_requirement_skill,
    get_goal_requirement_graph,
    remove_goal_skill as remove_requirement_skill,
)
from app.features.skill_catalog import SkillGraph, get_skill_graph
from app.features.skill_profile.service import get_learner_profile_view

router = APIRouter()


def render_goal_requirements(
    request: Request,
    session: Session,
    graph: SkillGraph,
    query: str = "",
):
    profile = get_learner_profile_view(session, graph)
    held_skill_ids = {item.skill.id for item in profile.skills}
    goal_requirements = get_goal_requirement_graph(
        session, graph, profile.id, held_skill_ids
    )
    return templates.TemplateResponse(
        request=request,
        name="gap_analysis/goal_requirements.html",
        context={
            "goal_requirements": goal_requirements,
            "search_query": query,
            "search_results": graph.search(query),
            "goal_skill_ids": {
                requirement.skill.id
                for requirement in goal_requirements.skills
                if requirement.is_goal_skill
            },
            "requirement_notice": None,
        },
    )


@router.get("/skills/search", name="search_goal_skills")
def search_goal_skills(
    request: Request,
    query: str = Query(default="", alias="q"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    return render_goal_requirements(request, session, graph, query)


@router.post("/goal/skills", name="add_goal_skill")
def add_goal_skill(
    request: Request,
    skill_id: int = Form(),
    query: str = Form(default="", alias="q"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = get_learner_profile_view(session, graph)
    add_requirement_skill(session, graph, profile.id, skill_id)
    return render_goal_requirements(request, session, graph, query)


@router.delete("/goal/skills/{skill_id}", name="remove_goal_skill")
def remove_goal_skill(
    skill_id: int,
    request: Request,
    query: str = Form(default="", alias="q"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = get_learner_profile_view(session, graph)
    remove_requirement_skill(session, graph, profile.id, skill_id)
    return render_goal_requirements(request, session, graph, query)


