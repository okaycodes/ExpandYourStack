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
    years_experience: int = Field(default=0, ge=0, le=2**63 - 1)


def skill_form_docs(*, adding: bool) -> dict:
    """Document raw forms that distinguish blank fields from omitted defaults."""
    schema = SkillEntry.model_json_schema()
    fields = schema["properties"]
    # Inline the enum because Pydantic's local reference is relative to the schema root.
    fields["proficiency"].pop("$ref")
    fields["proficiency"].update(schema.pop("$defs")["Proficiency"])
    if not adding:
        del fields["skill_id"]
        schema["required"] = list(fields)
        for field in fields.values():
            field.pop("default", None)
    return {
        "requestBody": {
            "required": True,
            "content": {"application/x-www-form-urlencoded": {"schema": schema}},
        }
    }
