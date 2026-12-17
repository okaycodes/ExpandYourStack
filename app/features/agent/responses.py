from fastapi import Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.htmx import is_htmx_request
from app.core.templates import templates
from app.features.agent.schemas import ChallengeReference, HistoryContext, TaskCompletionUpdate
from app.features.progress import get_current_learning_path
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view


def learning_coach_response(
    request: Request, session: Session, graph: SkillGraph, *, practice_error: str | None = None, dedicated: bool = False, hide_practice: bool = False, selection: ChallengeReference | None = None, workspace: bool = False, completed_skill: str | None = None
) -> Response:
    preview = not workspace and is_htmx_request(request) and (request.headers.get("HX-Target") == "coach-preview" or request.method == "POST")
    profile = get_learner_profile_view(session, graph)
    history_context: HistoryContext = {}
    if (request.url.path == "/ai-learning-coach" and not preview) or dedicated:
        from app.features.agent.history import read_history
        from app.features.agent.errors import PracticeError
        from sqlalchemy.exc import SQLAlchemyError
        try:
            history_context = read_history(session, graph, profile,
                str(selection.goal_id) if selection else request.query_params.get("goal_id"),
                str(selection.skill_id) if selection else request.query_params.get("skill_id"),
                str(selection.challenge_id) if selection else request.query_params.get("challenge_id"))
        except (PracticeError, SQLAlchemyError) as error:
            history_context = {"history": [], "practice": None}
            practice_error = str(error) if isinstance(error, PracticeError) else "Could not load practice history. Reload Coach and try again."
    if hide_practice or request.query_params.get("practice_changed"):
        history_context.update(practice=None, history=[])
    return templates.TemplateResponse(
        request=request,
        name="agent/recommendation.html" if preview else "agent/coach.html",
        headers={"Vary": "HX-Request, HX-Target, HX-History-Restore-Request"},
        context={
            "learning_path": get_current_learning_path(session, graph, profile=profile),
            "goal": profile.goal,
            "dedicated": dedicated,
            "practice": None,
            **history_context,
            "practice_error": practice_error or request.query_params.get("practice_error"),
            "completed_skill": completed_skill or request.query_params.get("completed_skill"),
        },
    )


async def practice_response(request: Request, session: Session, graph: SkillGraph, provider) -> Response:
    from fastapi.responses import RedirectResponse
    from app.features.agent.practice import create_practice
    from app.features.agent.errors import PracticeError
    error = None
    changed = False
    try:
        changed = await create_practice(session, graph, provider)
    except PracticeError as failure:
        error = str(failure)
    if is_htmx_request(request):
        return learning_coach_response(request, session, graph, practice_error=error, dedicated=True, hide_practice=changed)
    from urllib.parse import urlencode
    destination = "/ai-learning-coach"
    if changed:
        destination += "?practice_changed=1"
    if error:
        destination += "?" + urlencode({"practice_error": error})
    return RedirectResponse(destination, status_code=303)


async def task_completion_response(request: Request, session: Session, graph: SkillGraph, task_id: str) -> Response:
    from urllib.parse import urlencode
    from fastapi.responses import RedirectResponse
    from pydantic import ValidationError
    from app.features.agent.errors import PracticeError
    from app.features.agent.tasks import set_task_completion

    form = await request.form()
    selection = None
    error = None
    try:
        selection = TaskCompletionUpdate.model_validate({
            "task_id": task_id,
            "challenge_id": form.get("challenge_id"),
            "goal_id": form.get("goal_id"),
            "skill_id": form.get("skill_id"),
            "step_incarnation": form.get("step_incarnation"),
            "done": form.get("done", "false"),
        })
        set_task_completion(session, graph, selection)
    except ValidationError:
        error = "This saved task is unavailable. Reload Coach and try again."
    except PracticeError as failure:
        error = str(failure)
    if is_htmx_request(request):
        return learning_coach_response(request, session, graph, dedicated=True, practice_error=error, selection=selection)
    query = {}
    if selection is not None:
        query.update(goal_id=str(selection.goal_id), skill_id=str(selection.skill_id), challenge_id=str(selection.challenge_id))
    if error:
        query["practice_error"] = error
    return RedirectResponse("/ai-learning-coach?" + urlencode(query), status_code=303)


async def coach_completion_response(request: Request, session: Session, graph: SkillGraph, challenge_id: str) -> Response:
    from urllib.parse import urlencode
    from fastapi.responses import RedirectResponse
    from pydantic import ValidationError
    from app.core.htmx import trigger_after_swap
    from app.features.agent.completion import complete_practice_skill
    from app.features.agent.errors import PracticeError

    form = await request.form()
    selection = None
    error = None
    completed = None
    try:
        selection = ChallengeReference.model_validate({
            "challenge_id": challenge_id,
            "goal_id": form.get("goal_id"),
            "skill_id": form.get("skill_id"),
            "step_incarnation": form.get("step_incarnation"),
        })
        completed = complete_practice_skill(session, graph, selection)
    except ValidationError:
        error = "This saved challenge is unavailable. Reload Coach and try again."
    except PracticeError as failure:
        error = str(failure)

    query = {}
    if completed is not None:
        selection = None
        query['completed_skill'] = completed
    elif error:
        query['practice_error'] = error
        if selection is not None:
            query.update(goal_id=str(selection.goal_id), skill_id=str(selection.skill_id), challenge_id=str(selection.challenge_id))
    destination = '/ai-learning-coach?' + urlencode(query)
    if not is_htmx_request(request):
        return RedirectResponse(destination, status_code=303)
    response = learning_coach_response(request, session, graph, dedicated=True, workspace=True,
        practice_error=error, selection=selection, completed_skill=completed)
    response.headers['HX-Retarget'] = '#workspace'
    response.headers['HX-Reswap'] = 'outerHTML'
    if completed is not None:
        response.headers['HX-Push-Url'] = destination
        return trigger_after_swap(response, 'progressChanged')
    return response
