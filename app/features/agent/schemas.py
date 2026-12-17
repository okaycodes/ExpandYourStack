from __future__ import annotations

from dataclasses import dataclass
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
    tasks: tuple[TaskView, ...]
    goal: str
    can_complete: bool


class HistoryContext(TypedDict, total=False):
    history: list[HistoryEntry]
    history_goal: GoalView
    history_skill: int | None
    practice: HistoryDetail | None


@dataclass(frozen=True)
class TaskView:
    id: int
    instruction: str
    done: bool


class ChallengeReference(BaseModel):
    challenge_id: int = Field(gt=0, le=2**63 - 1)
    goal_id: int = Field(gt=0, le=2**63 - 1)
    skill_id: int = Field(gt=0, le=2**63 - 1)
    step_incarnation: str = Field(pattern=r"^[0-9a-f]{32}$")


class ReadinessQuizCompletionReference(BaseModel):
    result_id: int = Field(gt=0, le=2**63 - 1)
    goal_id: int = Field(gt=0, le=2**63 - 1)
    skill_id: int = Field(gt=0, le=2**63 - 1)
    step_incarnation: str = Field(pattern=r"^[0-9a-f]{32}$")


class TaskCompletionUpdate(ChallengeReference):
    task_id: int = Field(gt=0, le=2**63 - 1)
    done: bool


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


class ReadinessQuizQuestion(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    level: str
    prompt: str
    options: list[str] = Field(min_length=4, max_length=4)
    correct_option: str
    explanation: str


class ReadinessQuizContent(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")
    questions: list[ReadinessQuizQuestion] = Field(min_length=20, max_length=20)

    @field_validator("questions")
    @classmethod
    def validate_questions(cls, questions: list[ReadinessQuizQuestion]) -> list[ReadinessQuizQuestion]:
        levels = ("Basic", "Intermediate", "Advanced", "Expert")
        if [question.level for question in questions] != [level for level in levels for _ in range(5)]:
            raise ValueError("Quiz must contain five ordered questions per level")
        for question in questions:
            if not question.prompt.strip() or not question.explanation.strip():
                raise ValueError("Question text and explanation must not be blank")
            if any(not option.strip() for option in question.options):
                raise ValueError("Answer options must not be blank")
            if len({option.strip().casefold() for option in question.options}) != 4:
                raise ValueError("Answer options must be distinct")
            if question.correct_option not in {"A", "B", "C", "D"}:
                raise ValueError("Correct option must identify one of the four options")
        return questions


class ReadinessQuizContext(BaseModel):
    goal: str
    active_skill: str
    held_skills: list[PracticeSkillContext]
