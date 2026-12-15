from fastapi import Request

from app.features.agent.provider import GoalSkillSuggestionProvider


def get_goal_skill_suggestion_provider(
    request: Request,
) -> GoalSkillSuggestionProvider:
    return request.app.state.goal_skill_suggestion_provider
