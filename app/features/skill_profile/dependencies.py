from typing import Annotated

from fastapi import Form, Request
from pydantic import ValidationError

from app.features.skill_profile.errors import ProfileError
from app.features.skill_profile.schemas import SkillEntry


def get_skill_entries(
    skill_ids: Annotated[list[str], Form(default_factory=list)],
    proficiency_levels: Annotated[list[str], Form(default_factory=list)],
    years_experience: Annotated[list[str], Form(default_factory=list)],
) -> list[SkillEntry]:
    if not len(skill_ids) == len(proficiency_levels) == len(years_experience):
        raise ProfileError("Each skill needs a proficiency level and years of experience.")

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


async def get_new_skill(request: Request) -> SkillEntry:
    return await _skill_entry(request)


async def get_edited_skill(request: Request, skill_id: int) -> SkillEntry:
    return await _skill_entry(request, skill_id)


async def _skill_entry(request: Request, skill_id: int | None = None) -> SkillEntry:
    form = await request.form()
    draft = {
        "skill_id": form.get("skill_id", "") if skill_id is None else str(skill_id),
        "proficiency": form.get("proficiency", "Basic" if skill_id is None else ""),
        "years_experience": form.get("years_experience", "0" if skill_id is None else ""),
    }
    request.state.draft = draft
    request.state.open_dialog = "add-skill" if skill_id is None else f"edit-{skill_id}"
    try:
        return SkillEntry.model_validate(draft)
    except ValidationError as error:
        raise ProfileError(
            "Choose a catalog skill, a proficiency and zero or more whole years of experience."
        ) from error
