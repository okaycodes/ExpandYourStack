from fastapi import APIRouter, Depends, Form, Query, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.gap_analysis.responses import (
    NOTICES,
    render_goal_requirements,
    requirement_changed_response,
)
from app.features.gap_analysis.service import (
    add_goal_skill as add_requirement_skill,
    remove_goal_skill as remove_requirement_skill,
)
from app.features.skill_catalog import SkillGraph, get_skill_graph

router = APIRouter()


@router.get("/skill-gap-analysis", name="skill_gap_analysis")
def skill_gap_analysis(
    request: Request,
    notice: str = "",
    selected: int | None = None,
    query: str = Query(default="", alias="q"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return render_goal_requirements(
        request, session, graph, query, NOTICES.get(notice), expanded=True, selected=selected
    )


@router.get("/skills/search", name="search_goal_skills")
def search_goal_skills(
    request: Request,
    query: str = Query(default="", alias="q"),
    expanded: bool = Query(default=False),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return render_goal_requirements(request, session, graph, query, expanded=expanded)


@router.get("/goal/requirements", name="goal_requirements_fragment")
def goal_requirements_fragment(
    request: Request,
    query: str = Query(default="", alias="q"),
    selected: int | None = None,
    requirement_notice: str | None = Query(default=None, alias="notice"),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return render_goal_requirements(
        request, session, graph, query, requirement_notice, selected=selected
    )


@router.post("/goal/skills", name="add_goal_skill")
def add_goal_skill(
    request: Request,
    skill_id: int = Form(),
    query: str = Form(default="", alias="q"),
    expanded: bool = Form(False),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    request.state.search_query = query
    add_requirement_skill(session, graph, skill_id)
    return requirement_changed_response(
        request, session, graph, query, expanded=expanded, notice="added"
    )


@router.post(
    "/goal/skills/{skill_id}", name="remove_goal_skill_form", include_in_schema=False
)
@router.delete("/goal/skills/{skill_id}", name="remove_goal_skill")
def remove_goal_skill(
    skill_id: int,
    request: Request,
    query: str = Form(default="", alias="q"),
    expanded: bool = Form(False),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    request.state.search_query = query
    remove_requirement_skill(session, graph, skill_id)
    return requirement_changed_response(
        request, session, graph, query, expanded=expanded, notice="removed"
    )
