class GoalSkillSuggestionError(Exception):
    """Raised when the agent cannot return a valid goal-skill suggestion."""


class PracticeError(Exception):
    """Raised when practice cannot be generated or saved safely."""
