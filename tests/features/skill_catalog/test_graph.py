import json
from pathlib import Path

import pytest

from app.features.skill_catalog import SkillGraph


def test_supplied_graph_exposes_skill_parents_and_full_ancestor_chain() -> None:
    catalog_path = Path(__file__).resolve().parents[3] / "skills.json"

    graph = SkillGraph.from_file(catalog_path)

    assert graph.get_skill(26).name == "TypeScript"
    assert graph.get_skill(26).parent_id == 7
    assert graph.get_skill_by_name("JavaScript").id == 7
    assert [skill.name for skill in graph.ancestors(113)] == ["JavaScript", "Node.js"]


def test_graph_rejects_a_missing_parent_reference(tmp_path: Path) -> None:
    catalog_path = tmp_path / "skills.json"
    catalog_path.write_text(
        json.dumps([{"id": 1, "name": "Child", "parent_id": 999}]),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="parent"):
        SkillGraph.from_file(catalog_path)


def test_graph_rejects_duplicate_skill_ids(tmp_path: Path) -> None:
    catalog_path = tmp_path / "skills.json"
    catalog_path.write_text(
        json.dumps(
            [
                {"id": 1, "name": "First", "parent_id": None},
                {"id": 1, "name": "Second", "parent_id": None},
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="duplicate"):
        SkillGraph.from_file(catalog_path)


def test_graph_rejects_cyclic_parent_relationships(tmp_path: Path) -> None:
    catalog_path = tmp_path / "skills.json"
    catalog_path.write_text(
        json.dumps(
            [
                {"id": 1, "name": "First", "parent_id": 2},
                {"id": 2, "name": "Second", "parent_id": 1},
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="cycle"):
        SkillGraph.from_file(catalog_path)


def test_graph_rejects_a_non_integer_skill_id(tmp_path: Path) -> None:
    catalog_path = tmp_path / "skills.json"
    catalog_path.write_text(
        json.dumps([{"id": "1", "name": "Skill", "parent_id": None}]),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="ID"):
        SkillGraph.from_file(catalog_path)
