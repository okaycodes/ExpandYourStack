from typing import Annotated

from fastapi import Form, Request
from pydantic import ValidationError

from app.features.skill_profile.errors import ProfileError
from app.features.skill_profile.schemas import SkillEntry


def get_skill_entries(
    request: Request,
    goal: Annotated[str, Form()],
    skill_ids: Annotated[list[str], Form(default_factory=list)],
    proficiency_levels: Annotated[list[str], Form(default_factory=list)],
    years_experience: Annotated[list[str], Form(default_factory=list)],
) -> list[SkillEntry]:
    # The exception handler receives the request state after form parsing.
    request.state.draft_goal = goal
    if not len(skill_ids) == len(proficiency_levels) == len(years_experience):
        raise ProfileError("Each skill needs a proficiency level and years of experience.")

    if len(set(skill_ids)) == len(skill_ids):
        request.state.draft_skills = {
            skill_id: {"proficiency_level": level, "years_experience": years}
            for skill_id, level, years in zip(
                skill_ids, proficiency_levels, years_experience, strict=True
            )
        }

    try:
        entries = [
            SkillEntry.model_validate(
                {"skill_id": skill_id, "proficiency": level, "years_experience": years}
            )
            for skill_id, level, years in zip(
                skill_ids, proficiency_levels, years_experience, strict=True
            )
        ]
    except ValidationError as error:
        raise ProfileError(
            "Check your skill selection and proficiency. Enter zero or more whole years of experience."
        ) from error

    if len(entries) != len({entry.skill_id for entry in entries}):
        raise ProfileError("A skill can only appear once in the profile.")
    return entries
