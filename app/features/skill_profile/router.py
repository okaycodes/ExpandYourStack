from pathlib import Path

from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view

APP_DIRECTORY = Path(__file__).resolve().parents[2]
templates = Jinja2Templates(
    directory=[
        APP_DIRECTORY / "shared" / "templates",
        Path(__file__).parent / "templates",
    ]
)

router = APIRouter()


@router.get("/", name="dashboard")
def dashboard(
    request: Request,
    session: Session = Depends(get_database_session),
):
    graph: SkillGraph = request.app.state.skill_graph
    profile = get_learner_profile_view(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="skill_profile/dashboard.html",
        context={"profile": profile},
    )
