from app.core.exceptions import ApplicationError


class UnknownGoalSkillError(ApplicationError):
    """Raised when a goal requirement references a skill outside the catalog."""

    status_code = 404
