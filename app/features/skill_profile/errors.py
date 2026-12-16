from app.core.exceptions import ApplicationError


class ProfileError(ApplicationError):
    """Base exception for profile use-case errors."""

    status_code = 422


class UnknownSkillError(ProfileError):
    """Raised when a profile action refers to a skill outside the catalog."""


class ProfileSaveError(ProfileError):
    status_code = 503
