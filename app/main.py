from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core.database import (
    DEFAULT_DATABASE_PATH,
    create_database_engine,
    create_session_factory,
)
from app.core.migrations import upgrade_database
from app.features.health.router import router as health_router
from app.features.gap_analysis.service import ensure_demo_goal_requirements
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.router import router as skill_profile_router
from app.features.skill_profile.errors import ProfileError
from app.features.skill_profile.service import ensure_demo_profile

APP_DIRECTORY = Path(__file__).parent
DEFAULT_SKILL_CATALOG_PATH = Path(__file__).resolve().parents[1] / "skills.json"


def create_app(
    database_path: Path = DEFAULT_DATABASE_PATH,
    skill_catalog_path: Path = DEFAULT_SKILL_CATALOG_PATH,
) -> FastAPI:
    engine = create_database_engine(database_path)
    graph = SkillGraph.from_file(skill_catalog_path)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
        try:
            upgrade_database(engine)
            with application.state.session_factory() as session:
                learner_profile_id = ensure_demo_profile(session, graph)
                ensure_demo_goal_requirements(session, graph, learner_profile_id)
            yield
        finally:
            engine.dispose()

    application = FastAPI(lifespan=lifespan)
    application.state.database_engine = engine
    application.state.session_factory = create_session_factory(engine)
    application.state.skill_graph = graph

    @application.exception_handler(ProfileError)
    async def handle_profile_error(request: Request, error: ProfileError):
        return JSONResponse(status_code=422, content={"detail": str(error)})

    application.mount(
        "/static",
        StaticFiles(directory=APP_DIRECTORY / "shared" / "static"),
        name="static",
    )
    application.include_router(health_router)
    application.include_router(skill_profile_router)
    return application


app = create_app()
