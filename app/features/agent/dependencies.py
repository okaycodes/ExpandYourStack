from fastapi import Request

from app.features.agent.providers.goal_skills import GoalSkillSuggestionProvider


def get_goal_skill_suggestion_provider(
    request: Request,
) -> GoalSkillSuggestionProvider:
    return request.app.state.goal_skill_suggestion_provider


from app.features.agent.providers.practice import PracticeProvider


def get_practice_provider(request: Request) -> PracticeProvider:
    return request.app.state.practice_provider


from app.features.agent.providers.quiz import QuizProvider


def get_quiz_provider(request: Request) -> QuizProvider:
    return request.app.state.quiz_provider
