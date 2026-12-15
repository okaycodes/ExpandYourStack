from app.core.exceptions import ApplicationError


class ProgressError(ApplicationError):
    """Base exception for progress actions."""

    status_code = 422


class SkillNotRequiredError(ProgressError):
    """Raised when a learner completes a skill outside the current graph."""

