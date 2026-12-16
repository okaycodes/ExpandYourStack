from dataclasses import dataclass
from urllib.parse import urlencode

from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from sqlalchemy.orm import Session

from app.core.htmx import is_htmx_request, trigger_after_swap
from app.core.templates import templates
from app.features.progress.errors import SkillNotRequiredError
from app.features.progress.service import get_current_learning_path
from app.features.skill_catalog import SkillGraph


@dataclass(frozen=True)
class CompletionSource:
    full_path: bool
    expanded: bool
    query: str

    def redirect(self, *, stale: bool = False) -> RedirectResponse:
        if self.expanded:
            notice = "stale-step" if stale else "completed"
            params = urlencode({"notice": notice, "q": self.query})
            return RedirectResponse(url=f"/skill-gap-analysis?{params}", status_code=303)

        destination = "/learning-path" if self.full_path else "/"
        if stale:
            destination += "?notice=stale-step"
        return RedirectResponse(url=destination, status_code=303)


def _render_learning_path(
    request: Request,
    session: Session,
    graph: SkillGraph,
    *,
    full_path: bool = False,
    page: bool = False,
    completed_skill: str | None = None,
) -> Response:
    from app.features.skill_profile.service import get_learner_profile_view
    profile = get_learner_profile_view(session, graph)
    return templates.TemplateResponse(
        request=request,
        name="progress/full_path.html" if page else "progress/learning_path.html",
        headers={"Vary": "HX-Request, HX-Target"},
        context={
            "learning_path": get_current_learning_path(session, graph, profile=profile),
            "profile": profile,
            "full_path": full_path,
            "completed_skill": completed_skill,
        },
    )


def learning_path_response(
    request: Request, session: Session, graph: SkillGraph, *, full_path: bool
) -> Response:
    if not full_path and not is_htmx_request(request):
        return RedirectResponse(
            url="/learning-path", status_code=303, headers={"Vary": "HX-Request"}
        )

    panel = is_htmx_request(request) and request.headers.get("HX-Target") == "learning-path"
    return _render_learning_path(
        request, session, graph, full_path=full_path, page=full_path and not panel
    )


def completion_response(
    request: Request,
    session: Session,
    graph: SkillGraph,
    source: CompletionSource,
    skill_name: str,
) -> Response:
    if not is_htmx_request(request):
        return source.redirect()

    if source.expanded:
        response = Response("Skill marked complete.", media_type="text/plain")
    else:
        response = _render_learning_path(
            request, session, graph, full_path=source.full_path, completed_skill=skill_name
        )
    return trigger_after_swap(response, "progressChanged")


def skill_not_required_response(request: Request, error: Exception) -> Response:
    if not isinstance(error, SkillNotRequiredError):
        raise error
    if is_htmx_request(request) or "text/html" not in request.headers.get("accept", ""):
        return JSONResponse({"detail": str(error)}, status_code=error.status_code)

    source: CompletionSource = request.state.completion_source
    return source.redirect(stale=True)
