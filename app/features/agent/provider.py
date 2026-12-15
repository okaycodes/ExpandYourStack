import json
import os
from typing import Protocol

from openai import OpenAI, OpenAIError

from app.features.agent.errors import GoalSkillSuggestionError
from app.features.agent.schemas import GoalSkillSuggestion
from app.features.skill_catalog import Skill


class GoalSkillSuggestionProvider(Protocol):
    def suggest_goal_skill_ids(
        self, goal: str, catalog: tuple[Skill, ...]
    ) -> object: ...


class OpenAIGoalSkillSuggestionProvider:
    def suggest_goal_skill_ids(
        self, goal: str, catalog: tuple[Skill, ...]
    ) -> object:
        catalog_data = [{"id": skill.id, "name": skill.name} for skill in catalog]
        try:
            response = OpenAI().responses.parse(
                model=os.getenv("OPENAI_MODEL", "gpt-6-luna"),
                instructions=(
                    "Choose catalog skills that directly support the learner's goal. "
                    "Return their catalog IDs in skill_ids. Do not add prerequisites; "
                    "the application derives those from the skill graph."
                ),
                input=json.dumps({"goal": goal, "catalog": catalog_data}),
                text_format=GoalSkillSuggestion,
            )
        except OpenAIError as error:
            raise GoalSkillSuggestionError(
                "The goal-skill suggestion provider failed"
            ) from error

        if response.output_parsed is None:
            raise GoalSkillSuggestionError(
                "The provider did not return a structured goal-skill suggestion"
            )
        return response.output_parsed.skill_ids
