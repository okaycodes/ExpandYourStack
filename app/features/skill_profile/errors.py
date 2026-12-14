class ProfileError(Exception):
    """Base exception for profile use-case errors."""


class UnknownSkillError(ProfileError):
    """Raised when a profile action refers to a skill outside the catalog."""
