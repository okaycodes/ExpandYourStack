from pathlib import Path

from fastapi import APIRouter, Depends, Form, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.dependencies import (
    get_skill_entries,
    get_skill_graph,
)
from app.features.skill_profile.schemas import Proficiency, SkillEntry
from app.features.skill_profile.service import (
    LearnerProfileView,
    add_skill as add_profile_skill,
    get_learner_profile_view,
    remove_skill as remove_profile_skill,
    save_profile,
)

APP_DIRECTORY = Path(__file__).resolve().parents[2]
templates = Jinja2Templates(
    directory=[
        APP_DIRECTORY / "shared" / "templates",
        Path(__file__).parent / "templates",
    ]
)

router = APIRouter()


def render_dashboard(
    request: Request, profile: LearnerProfileView, graph: SkillGraph
):
    return templates.TemplateResponse(
        request=request,
        name="skill_profile/dashboard.html",
        context={
            "profile": profile,
            "proficiency_levels": list(Proficiency),
            "catalog_skills": graph.all_skills(),
        },
    )


@router.get("/", name="dashboard")
def dashboard(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = get_learner_profile_view(session, graph)
    return render_dashboard(request, profile, graph)


@router.put("/profile", name="update_profile")
def update_profile(
    request: Request,
    goal: str = Form(),
    skills: list[SkillEntry] = Depends(get_skill_entries),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = save_profile(session, graph, goal, skills)
    return render_dashboard(request, profile, graph)


@router.post("/profile/skills", name="add_skill")
def add_skill(
    request: Request,
    skill_id: int = Form(),
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = add_profile_skill(session, graph, skill_id)
    return render_dashboard(request, profile, graph)


@router.delete("/profile/skills/{skill_id}", name="remove_skill")
def remove_skill(
    skill_id: int,
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
):
    profile = remove_profile_skill(session, graph, skill_id)
    return render_dashboard(request, profile, graph)
