from pydantic import BaseModel, ConfigDict


class GoalSkillSuggestion(BaseModel):
    model_config = ConfigDict(strict=True)

    skill_ids: list[int]
