from enum import StrEnum

from pydantic import BaseModel, Field


class Proficiency(StrEnum):
    BASIC = "Basic"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"
    EXPERT = "Expert"


class SkillEntry(BaseModel):
    skill_id: int
    proficiency: Proficiency = Proficiency.BASIC
    years_experience: int = Field(default=0, ge=0)
