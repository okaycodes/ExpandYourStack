from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.database import (
    DEFAULT_DATABASE_PATH,
    create_database_engine,
    create_session_factory,
)
from app.core.exceptions import register_exception_handlers
from app.core.migrations import upgrade_database
from app.features.agent import (
    GoalSkillSuggestionProvider,
    OpenAIGoalSkillSuggestionProvider,
)
from app.features.dashboard.router import router as dashboard_router
from app.features.gap_analysis.router import router as gap_analysis_router
from app.features.gap_analysis.service import ensure_demo_goal_requirements
from app.features.health.router import router as health_router
from app.features.progress.router import router as progress_router
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.errors import ProfileError
from app.features.skill_profile.router import (
    profile_error_response,
    router as skill_profile_router,
)
from app.features.skill_profile.service import ensure_demo_profile

APP_DIRECTORY = Path(__file__).parent
DEFAULT_SKILL_CATALOG_PATH = Path(__file__).resolve().parents[1] / "skills.json"


def create_app(
    database_path: Path = DEFAULT_DATABASE_PATH,
    skill_catalog_path: Path = DEFAULT_SKILL_CATALOG_PATH,
    goal_skill_suggestion_provider: GoalSkillSuggestionProvider | None = None,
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
    application.state.goal_skill_suggestion_provider = (
        OpenAIGoalSkillSuggestionProvider()
        if goal_skill_suggestion_provider is None
        else goal_skill_suggestion_provider
    )

    register_exception_handlers(application)
    application.add_exception_handler(ProfileError, profile_error_response)

    for feature in ("dashboard", "skill_profile", "gap_analysis", "progress"):
        application.mount(
            f"/static/{feature}",
            StaticFiles(directory=APP_DIRECTORY / "features" / feature / "static"),
            name=f"{feature}_static",
        )
    application.mount(
        "/static",
        StaticFiles(directory=APP_DIRECTORY / "shared" / "static"),
        name="static",
    )
    application.include_router(health_router)
    application.include_router(dashboard_router)
    application.include_router(progress_router)
    application.include_router(gap_analysis_router)
    application.include_router(skill_profile_router)
    return application


app = create_app()
