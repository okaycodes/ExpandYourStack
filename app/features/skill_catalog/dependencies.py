from fastapi import Request

from app.features.skill_catalog.graph import SkillGraph


def get_skill_graph(request: Request) -> SkillGraph:
    return request.app.state.skill_graph
