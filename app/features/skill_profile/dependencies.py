from typing import Annotated

from fastapi import Form, HTTPException, Request
from pydantic import ValidationError

from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.schemas import Proficiency, SkillEntry


def get_skill_graph(request: Request) -> SkillGraph:
    return request.app.state.skill_graph


def get_skill_entries(
    skill_ids: Annotated[list[int], Form(default_factory=list)],
    proficiency_levels: Annotated[list[Proficiency], Form(default_factory=list)],
    years_experience: Annotated[list[int], Form(default_factory=list)],
) -> list[SkillEntry]:
    if not len(skill_ids) == len(proficiency_levels) == len(years_experience):
        raise HTTPException(
            status_code=422,
            detail="Each skill needs a proficiency level and years of experience",
        )

    try:
        entries = [
            SkillEntry(
                skill_id=skill_id,
                proficiency=proficiency,
                years_experience=years,
            )
            for skill_id, proficiency, years in zip(
                skill_ids, proficiency_levels, years_experience, strict=True
            )
        ]
    except ValidationError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    if len(entries) != len({entry.skill_id for entry in entries}):
        raise HTTPException(
            status_code=422, detail="A skill can only appear once in the profile"
        )
    return entries
