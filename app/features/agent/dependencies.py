from fastapi import Request

from app.features.agent.provider import GoalSkillSuggestionProvider


def get_goal_skill_suggestion_provider(
    request: Request,
) -> GoalSkillSuggestionProvider:
    return request.app.state.goal_skill_suggestion_provider


from app.features.agent.practice_provider import PracticeProvider


def get_practice_provider(request: Request) -> PracticeProvider:
    return request.app.state.practice_provider
