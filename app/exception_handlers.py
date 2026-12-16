from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.responses import Response

from app.core.database import database_session
from app.core.htmx import is_htmx_request
from app.features.dashboard.responses import render_dashboard
from app.features.skill_catalog import get_skill_graph
from app.features.goals.responses import goal_creation_error_response

from app.core.exceptions import ApplicationError
from app.features.gap_analysis.errors import UnknownGoalSkillError
from app.features.gap_analysis.responses import unknown_goal_skill_response
from app.features.progress.errors import SkillNotRequiredError
from app.features.progress.responses import skill_not_required_response
from app.features.skill_profile.errors import ProfileError
from app.features.skill_profile.responses import profile_error_response


def register_exception_handlers(application: FastAPI) -> None:
    application.add_exception_handler(ApplicationError, application_error_response)
    application.add_exception_handler(ProfileError, profile_action_error_response)
    application.add_exception_handler(UnknownGoalSkillError, unknown_goal_skill_response)
    application.add_exception_handler(SkillNotRequiredError, skill_not_required_response)


def profile_action_error_response(request: Request, error: Exception) -> Response:
    if not isinstance(error, ProfileError):
        raise error
    if request.scope["route"].name == "create_learning_goal":
        return goal_creation_error_response(request, error)
    if (request.scope["route"].name == "update_goal"
        and not is_htmx_request(request) and "text/html" in request.headers.get("accept", "")):
        with database_session(request) as session:
            return render_dashboard(
                request, session, get_skill_graph(request),
                goal_draft=request.state.draft_goal, goal_error=str(error),
                status_code=error.status_code,
            )
    return profile_error_response(request, error)


async def application_error_response(request: Request, error: Exception) -> JSONResponse:
    if not isinstance(error, ApplicationError):
        raise error
    return JSONResponse(status_code=error.status_code, content={"detail": str(error)})
