from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.core.config import load_environment
from app.core.database import (
    DEFAULT_DATABASE_PATH,
    create_database_engine,
    create_session_factory,
)
from app.core.migrations import upgrade_database
from app.exception_handlers import register_exception_handlers
from app.features.agent import (
    GoalSkillSuggestionProvider,
    OpenAIGoalSkillSuggestionProvider,
)
from app.features.agent.providers.practice import PracticeProvider, OpenAIPracticeProvider
from app.features.agent.providers.quiz import QuizProvider, OpenAIQuizProvider
from app.features.agent.router import router as agent_router
from app.features.dashboard.router import router as dashboard_router
from app.features.gap_analysis.router import router as gap_analysis_router
from app.features.gap_analysis.service import (
    ensure_demo_goal_requirements,
    prepare_goal_requirements,
    save_prepared_goal_requirements,
)
from app.features.goals.router import router as goals_router
from app.features.health.router import router as health_router
from app.features.progress.router import router as progress_router
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.router import router as skill_profile_router
from app.features.skill_profile.service import activate_goal, ensure_demo_profile, get_learner_profile_view, save_goal_change

load_environment()

APP_DIRECTORY = Path(__file__).parent
DEFAULT_SKILL_CATALOG_PATH = Path(__file__).resolve().parents[1] / "skills.json"


def create_app(
    database_path: Path = DEFAULT_DATABASE_PATH,
    skill_catalog_path: Path = DEFAULT_SKILL_CATALOG_PATH,
    goal_skill_suggestion_provider: GoalSkillSuggestionProvider | None = None,
    practice_provider: PracticeProvider | None = None,
    quiz_provider: QuizProvider | None = None,
) -> FastAPI:
    engine = create_database_engine(database_path)
    graph = SkillGraph.from_file(skill_catalog_path)

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncGenerator[None, None]:
        try:
            upgrade_database(engine, skill_catalog_path)
            with application.state.session_factory() as session:
                ensure_demo_profile(session, graph)
                profile = get_learner_profile_view(session, graph)
                ensure_demo_goal_requirements(session, graph, profile.active_goal_id)
            yield
        finally:
            engine.dispose()

    application = FastAPI(lifespan=lifespan)
    application.state.practice_provider = OpenAIPracticeProvider() if practice_provider is None else practice_provider
    application.state.quiz_provider = OpenAIQuizProvider() if quiz_provider is None else quiz_provider
    application.state.database_engine = engine
    application.state.session_factory = create_session_factory(engine)
    application.state.skill_graph = graph
    application.state.goal_skill_suggestion_provider = (
        OpenAIGoalSkillSuggestionProvider()
        if goal_skill_suggestion_provider is None
        else goal_skill_suggestion_provider
    )

    application.state.goal_profile_activator = activate_goal
    application.state.goal_profile_reader = get_learner_profile_view
    application.state.goal_profile_saver = save_goal_change
    application.state.goal_requirement_preparer = prepare_goal_requirements
    application.state.goal_requirements_initializer = save_prepared_goal_requirements

    register_exception_handlers(application)

    for feature in ("dashboard", "skill_profile", "gap_analysis", "progress", "agent", "goals"):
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
    application.include_router(goals_router)
    application.include_router(health_router)
    application.include_router(agent_router)
    application.include_router(dashboard_router)
    application.include_router(progress_router)
    application.include_router(gap_analysis_router)
    application.include_router(skill_profile_router)
    return application


app = create_app()
