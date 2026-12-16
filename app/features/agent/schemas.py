from __future__ import annotations

from typing import TYPE_CHECKING, TypedDict

from pydantic import BaseModel, ConfigDict, Field, field_validator


if TYPE_CHECKING:
    from app.features.agent.models import PracticeChallenge
    from app.features.goals.service import GoalView


class HistoryEntry(TypedDict):
    challenge: PracticeChallenge
    skill: str
    skill_id: int
    status: str


class HistoryDetail(HistoryEntry):
    tasks: tuple[str, ...]
    goal: str


class HistoryContext(TypedDict, total=False):
    history: list[HistoryEntry]
    history_goal: GoalView
    history_skill: int | None
    practice: HistoryDetail | None


class GoalSkillSuggestion(BaseModel):
    model_config = ConfigDict(strict=True)

    skill_ids: list[int]


class PracticeContent(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    title: str
    introduction: str
    tasks: list[str] = Field(min_length=3, max_length=5)
    expected_outcome: str
    estimated_minutes: int = Field(gt=0)

    @field_validator("title", "introduction", "expected_outcome")
    @classmethod
    def meaningful_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Practice text must not be blank")
        return value

    @field_validator("tasks")
    @classmethod
    def meaningful_tasks(cls, value: list[str]) -> list[str]:
        if any(not item.strip() for item in value):
            raise ValueError("Task instructions must not be blank")
        return value


class PracticeSkillContext(BaseModel):
    name: str
    proficiency: str
    years_experience: int


class PracticeContext(BaseModel):
    goal: str
    active_skill: str
    held_skills: list[PracticeSkillContext]
