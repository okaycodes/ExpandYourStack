from fastapi import Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.templates import templates
from app.features.agent.practice import get_latest_practice
from app.features.dashboard.service import get_dashboard_view
from app.features.gap_analysis.service import NO_MATCH_NOTICE
from app.features.skill_catalog import SkillGraph


def render_dashboard(
    request: Request, session: Session, graph: SkillGraph, *,
    notice: str | None = None, selected: int | None = None,
    goal_draft: str | None = None, goal_error: str | None = None,
    status_code: int = 200,
) -> Response:
    view = get_dashboard_view(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="dashboard/dashboard.html",
        status_code=status_code,
        context={
            "profile": view.profile,
            "practice": None if request.query_params.get("practice_changed") else get_latest_practice(session, view.profile.active_goal_id, graph),
            "practice_error": request.query_params.get("practice_error"),
            "goal_draft": goal_draft,
            "goal_error": goal_error,
            "metrics": view.metrics,
            "goal_requirements": view.goal_requirements,
            "learning_path": view.learning_path,
            "selected": selected,
            "goal_skill_ids": view.goal_requirements.goal_skill_ids,
            "search_query": "",
            "search_results": (),
            "goal_saved": notice in {"goal-saved", "goal-no-match"},
            "goal_notice": NO_MATCH_NOTICE if notice == "goal-no-match" else None,
            "invalid_goal": notice == "invalid-goal",
            "requirement_notice": NO_MATCH_NOTICE if notice == "no-match" else None,
        },
    )
