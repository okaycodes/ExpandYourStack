from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.core.exceptions import ApplicationError
from app.features.gap_analysis.errors import UnknownGoalSkillError
from app.features.gap_analysis.responses import unknown_goal_skill_response
from app.features.goals.responses import invalid_goal_reference_response, goal_deletion_error_response
from app.features.goals.schemas import InvalidGoalReference, GoalDeletionError
from app.features.progress.errors import SkillNotRequiredError
from app.features.progress.responses import skill_not_required_response
from app.features.skill_profile.errors import ProfileError
from app.features.skill_profile.responses import profile_error_response


def register_exception_handlers(application: FastAPI) -> None:
    application.add_exception_handler(GoalDeletionError, goal_deletion_error_response)
    application.add_exception_handler(InvalidGoalReference, invalid_goal_reference_response)
    application.add_exception_handler(ApplicationError, application_error_response)
    application.add_exception_handler(ProfileError, profile_error_response)
    application.add_exception_handler(UnknownGoalSkillError, unknown_goal_skill_response)
    application.add_exception_handler(SkillNotRequiredError, skill_not_required_response)


async def application_error_response(request: Request, error: Exception) -> JSONResponse:
    if not isinstance(error, ApplicationError):
        raise error
    return JSONResponse(status_code=error.status_code, content={"detail": str(error)})
