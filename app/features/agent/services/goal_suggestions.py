from app.features.agent.errors import GoalSkillSuggestionError
from app.features.agent.providers.goal_skills import GoalSkillSuggestionProvider
from app.features.skill_catalog import Skill


def suggest_goal_skill_ids(
    goal: str,
    catalog: tuple[Skill, ...],
    provider: GoalSkillSuggestionProvider,
) -> list[int]:
    try:
        suggestion = provider.suggest_goal_skill_ids(goal, catalog)
    except GoalSkillSuggestionError:
        raise
    except Exception as error:
        raise GoalSkillSuggestionError(
            "The goal-skill suggestion provider failed"
        ) from error

    if (
        not isinstance(suggestion, list)
        or not suggestion
        or any(type(skill_id) is not int for skill_id in suggestion)
        or len(suggestion) != len(set(suggestion))
    ):
        raise GoalSkillSuggestionError(
            "The provider returned an invalid goal-skill suggestion"
        )
    return suggestion
