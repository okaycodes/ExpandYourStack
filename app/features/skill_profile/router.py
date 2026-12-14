from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import (
    PROFICIENCY_LEVELS,
    get_learner_profile_view,
    update_learner_goal,
    update_profile_skills,
    validate_profile_experience,
    validate_profile_proficiency_levels,
    validate_profile_skill_fields,
    validate_profile_skill_ids,
)

APP_DIRECTORY = Path(__file__).resolve().parents[2]
templates = Jinja2Templates(
    directory=[
        APP_DIRECTORY / "shared" / "templates",
        Path(__file__).parent / "templates",
    ]
)

router = APIRouter()


def render_dashboard(request: Request, session: Session):
    graph: SkillGraph = request.app.state.skill_graph
    profile = get_learner_profile_view(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="skill_profile/dashboard.html",
        context={
            "profile": profile,
            "proficiency_levels": PROFICIENCY_LEVELS,
            "catalog_skills": graph.all_skills(),
        },
    )


@router.get("/", name="dashboard")
def dashboard(
    request: Request,
    session: Session = Depends(get_database_session),
):
    return render_dashboard(request, session)


@router.post("/profile", name="update_profile")
def update_profile(
    request: Request,
    goal: str = Form(),
    skill_ids: list[int] = Form(default=[]),
    proficiency_levels: list[str] = Form(default=[]),
    years_experience: list[int] = Form(default=[]),
    add_skill_id: int | None = Form(default=None),
    add_skill: str | None = Form(default=None),
    remove_skill_id: int | None = Form(default=None),
    skills_submitted: str | None = Form(default=None),
    session: Session = Depends(get_database_session),
):
    if add_skill_id is not None and add_skill is not None:
        skill_ids.append(add_skill_id)
        proficiency_levels.append("Basic")
        years_experience.append(0)

    graph: SkillGraph = request.app.state.skill_graph
    try:
        validate_profile_skill_fields(
            skill_ids, proficiency_levels, years_experience
        )
        validate_profile_skill_ids(graph, skill_ids)
        if remove_skill_id is not None and remove_skill_id in skill_ids:
            validate_profile_skill_ids(graph, [remove_skill_id])
            removed_index = skill_ids.index(remove_skill_id)
            skill_ids.pop(removed_index)
            proficiency_levels.pop(removed_index)
            years_experience.pop(removed_index)
        validate_profile_proficiency_levels(proficiency_levels)
        validate_profile_experience(years_experience)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    update_learner_goal(session, goal)
    if skills_submitted is not None or skill_ids:
        update_profile_skills(
            session,
            skill_ids,
            proficiency_levels,
            years_experience,
        )
    return render_dashboard(request, session)
