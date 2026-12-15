import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Skill:
    id: int
    name: str
    parent_id: int | None


class SkillGraph:
    def __init__(self, skills: list[Skill]) -> None:
        skill_ids = [skill.id for skill in skills]
        if len(skill_ids) != len(set(skill_ids)):
            raise ValueError("Skill catalog contains duplicate skill IDs")
        self._skills = {skill.id: skill for skill in skills}
        for skill in self._skills.values():
            if skill.parent_id is not None and skill.parent_id not in self._skills:
                raise ValueError(
                    f"Skill {skill.id} references missing parent {skill.parent_id}"
                )
        for skill in self._skills.values():
            visited: set[int] = set()
            current = skill
            while current.parent_id is not None:
                if current.id in visited:
                    raise ValueError("Skill catalog contains a parent cycle")
                visited.add(current.id)
                current = self._skills[current.parent_id]

    @classmethod
    def from_file(cls, catalog_path: Path) -> "SkillGraph":
        records = json.loads(catalog_path.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            raise ValueError("Skill catalog must contain a list of skills")

        skills: list[Skill] = []
        for record in records:
            if not isinstance(record, dict) or not {
                "id",
                "name",
                "parent_id",
            }.issubset(record):
                raise ValueError("Each skill must include id, name, and parent_id")
            if type(record["id"]) is not int:
                raise ValueError("Skill ID must be an integer")
            if not isinstance(record["name"], str) or not record["name"].strip():
                raise ValueError("Skill name must be a non-empty string")
            parent_id = record["parent_id"]
            if parent_id is not None and type(parent_id) is not int:
                raise ValueError("Skill parent ID must be an integer or null")
            skills.append(
                Skill(
                    id=record["id"],
                    name=record["name"],
                    parent_id=parent_id,
                )
            )
        return cls(skills)

    def get_skill(self, skill_id: int) -> Skill:
        return self._skills[skill_id]

    def get_skill_by_name(self, name: str) -> Skill:
        matches = [skill for skill in self._skills.values() if skill.name == name]
        if not matches:
            raise KeyError(name)
        if len(matches) > 1:
            raise ValueError(f"Skill name {name!r} is ambiguous")
        return matches[0]

    def all_skills(self) -> tuple[Skill, ...]:
        return tuple(self._skills.values())

    def search(self, query: str) -> tuple[Skill, ...]:
        normalized_query = query.strip().casefold()
        if not normalized_query:
            return ()
        return tuple(
            sorted(
                (
                    skill
                    for skill in self._skills.values()
                    if normalized_query in skill.name.casefold()
                ),
                key=lambda skill: skill.name.casefold(),
            )
        )

    def ancestors(self, skill_id: int) -> tuple[Skill, ...]:
        ancestors: list[Skill] = []
        parent_id = self.get_skill(skill_id).parent_id
        while parent_id is not None:
            parent = self.get_skill(parent_id)
            ancestors.insert(0, parent)
            parent_id = parent.parent_id
        return tuple(ancestors)
