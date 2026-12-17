from fastapi import Request
from fastapi import HTTPException
from dataclasses import replace
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.htmx import is_htmx_request
from app.core.templates import templates
from app.features.agent.schemas import ChallengeReference, HistoryContext, TaskCompletionUpdate
from app.features.progress import get_current_learning_path
from app.features.learning_paths.service import get_saved_step_context
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view


def learning_coach_response(
    request: Request, session: Session, graph: SkillGraph, *, practice_error: str | None = None, dedicated: bool = False, hide_practice: bool = False, selection: ChallengeReference | None = None, workspace: bool = False, completed_skill: str | None = None
) -> Response:
    preview = not workspace and is_htmx_request(request) and (request.headers.get("HX-Target") == "coach-preview" or request.method == "POST")
    profile = get_learner_profile_view(session, graph)
    history_context: HistoryContext = {}
    quiz_page = request.url.path == "/ai-learning-coach/readiness-quiz"
    if (request.url.path in {"/ai-learning-coach", "/ai-learning-coach/readiness-quiz"} and not preview) or dedicated:
        from app.features.agent.services.history import read_history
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
    from app.features.agent.models import ReadinessQuiz, ReadinessQuizQuestion, ReadinessQuizResult
    from sqlalchemy import select
    quiz = None
    quiz_questions = ()
    quiz_question = None
    quiz_question_number = 1
    quiz_result = None
    result_history = ()
    active_step_results = ()
    quiz_history = []
    visible_quiz_history = []
    if request.url.path in {"/ai-learning-coach", "/ai-learning-coach/readiness-quiz"} or dedicated:
        from app.features.goals.service import list_goals
        from app.features.learning_paths.service import get_saved_steps
        goals = list_goals(session, profile.id)
        for goal in goals:
            saved_steps = get_saved_steps(session, goal.id)
            step_ids = tuple(step_id for step_id, _ in saved_steps)
            if not step_ids:
                continue
            saved_quizzes = tuple(session.scalars(select(ReadinessQuiz).where(
                ReadinessQuiz.step_id.in_(step_ids)
            ).order_by(ReadinessQuiz.id.desc())))
            goal_path = get_current_learning_path(
                session, graph, profile=replace(profile, active_goal_id=goal.id, goal=goal.description)
            )
            statuses = {item.skill.id: item.status.value for item in goal_path.steps}
            step_skill_by_id = dict(saved_steps)
            for saved_quiz in saved_quizzes:
                result = session.scalar(select(ReadinessQuizResult).where(ReadinessQuizResult.quiz_id == saved_quiz.id))
                skill_id = step_skill_by_id[saved_quiz.step_id]
                quiz_history.append({
                    "quiz": saved_quiz,
                    "result": result,
                    "goal_id": goal.id,
                    "goal": goal.description,
                    "skill_id": skill_id,
                    "skill": graph.get_skill(skill_id).name,
                    "status": statuses.get(skill_id, "Excluded"),
                })
        active = get_current_learning_path(session, graph, profile=profile).active_step
        if active is not None:
            origin = get_saved_step_context(session, profile.active_goal_id, active.skill.id)
            if origin is not None:
                quiz = session.scalar(select(ReadinessQuiz).where(
                    ReadinessQuiz.step_id == origin.step_id,
                    ReadinessQuiz.step_incarnation == origin.incarnation,
                ).order_by(ReadinessQuiz.id.desc()))
        selected_quiz_id = request.query_params.get("quiz_id")
        if selected_quiz_id:
            item = next((entry for entry in quiz_history if str(entry["quiz"].id) == selected_quiz_id), None)
            if item is None:
                raise HTTPException(status_code=404, detail="Quiz not found")
            quiz = item["quiz"]
        if quiz is not None:
            quiz_questions = tuple(session.scalars(select(ReadinessQuizQuestion).where(
                ReadinessQuizQuestion.quiz_id == quiz.id
            ).order_by(ReadinessQuizQuestion.position)))
            raw_question = request.query_params.get("question", "1")
            try:
                quiz_question_number = int(raw_question)
            except ValueError as error:
                raise HTTPException(status_code=404, detail="Question not found") from error
            if not 1 <= quiz_question_number <= len(quiz_questions):
                raise HTTPException(status_code=404, detail="Question not found")
            quiz_question = quiz_questions[quiz_question_number - 1]
        wanted_result = request.query_params.get("result_id")
        if wanted_result:
            selected_result = next((entry for entry in quiz_history
                                    if entry["result"] is not None and str(entry["result"].id) == wanted_result), None)
            if selected_result is None:
                raise HTTPException(status_code=404, detail="Quiz result not found")
            quiz_result = selected_result["result"]
            quiz = selected_result["quiz"]
            quiz_questions = tuple(session.scalars(select(ReadinessQuizQuestion).where(
                ReadinessQuizQuestion.quiz_id == quiz.id
            ).order_by(ReadinessQuizQuestion.position)))
        elif request.query_params.get("quiz_submitted"):
            quiz_result = next((entry["result"] for entry in quiz_history
                                if entry["quiz"].id == (quiz.id if quiz else None) and entry["result"] is not None), None)
        active = get_current_learning_path(session, graph, profile=profile).active_step
        active_step_context = get_saved_step_context(session, profile.active_goal_id, active.skill.id) if active else None
        active_step_results = tuple(entry["result"] for entry in quiz_history
                                    if entry["result"] is not None and active_step_context is not None
                                    and entry["goal_id"] == profile.active_goal_id
                                    and entry["quiz"].step_id == active_step_context.step_id
                                    and entry["quiz"].step_incarnation == active_step_context.incarnation)
        if wanted_result:
            result_history = tuple(entry["result"] for entry in quiz_history if entry["result"] is not None
                                   and quiz is not None and entry["quiz"].step_id == quiz.step_id)
        else:
            result_history = active_step_results
        quiz_history_skill = next((entry["skill_id"] for entry in quiz_history
                                   if quiz is not None and entry["quiz"].id == quiz.id),
                                  active.skill.id if active is not None else None)
        visible_quiz_history = [entry for entry in quiz_history
                                if quiz_history_skill is not None and entry["skill_id"] == quiz_history_skill]
    return templates.TemplateResponse(
        request=request,
        name="agent/recommendation.html" if preview else "agent/coach.html",
        headers={"Vary": "HX-Request, HX-Target, HX-History-Restore-Request"},
        context={
            "learning_path": get_current_learning_path(session, graph, profile=profile),
            "goal": profile.goal,
            "active_goal_id": profile.active_goal_id,
            "dedicated": dedicated,
            "practice": None,
            **history_context,
            "practice_error": practice_error or request.query_params.get("practice_error"),
            "completed_skill": completed_skill or request.query_params.get("completed_skill"),
            "readiness_quiz": quiz,
            "quiz_page": quiz_page,
            "readiness_quiz_question": quiz_question,
            "readiness_quiz_questions": quiz_questions,
            "readiness_quiz_options": __import__("json").loads(quiz_question.options_json) if quiz_question else (),
            "readiness_quiz_question_number": quiz_question_number,
            "readiness_quiz_result": quiz_result,
            "readiness_quiz_result_history": result_history,
            "readiness_completion_result": next((item for item in active_step_results if item.ready), None),
            "readiness_quiz_history": visible_quiz_history,
            "readiness_quiz_result_answers": __import__("json").loads(quiz_result.answers_json) if quiz_result else {},
            "readiness_quiz_result_levels": __import__("json").loads(quiz_result.level_scores_json) if quiz_result else {},
            "readiness_quiz_review": [
                {"question": item, "options": __import__("json").loads(item.options_json)}
                for item in quiz_questions
            ] if quiz_result else (),
        },
    )


async def readiness_quiz_response(request: Request, session: Session, graph: SkillGraph, provider) -> Response:
    from fastapi.responses import RedirectResponse
    from app.features.agent.services.readiness_quiz import ReadinessQuizError, generate_readiness_quiz
    error = None
    changed = False
    try:
        changed = await generate_readiness_quiz(session, graph, provider)
    except ReadinessQuizError as failure:
        error = str(failure)
    if is_htmx_request(request):
        return learning_coach_response(request, session, graph, dedicated=True, practice_error=error)
    return RedirectResponse("/ai-learning-coach/readiness-quiz" + ("?quiz_error=1" if error else ""), status_code=303)


async def submit_readiness_quiz_response(request: Request, session: Session, quiz_id: int) -> Response:
    import json
    from fastapi import HTTPException
    from fastapi.responses import RedirectResponse
    from sqlalchemy import select
    from app.features.agent.services.readiness_quiz import ReadinessQuizError, submit_quiz_answers

    form = await request.form()
    answers: dict[str, str] = {
        key: value for key, value in form.items()
        if key.startswith("answer_") and isinstance(value, str)
    }
    try:
        submit_quiz_answers(session, quiz_id, answers)
    except ReadinessQuizError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return RedirectResponse("/ai-learning-coach/readiness-quiz?quiz_submitted=1", status_code=303)


async def quiz_completion_response(request: Request, session: Session, graph: SkillGraph, result_id: int) -> Response:
    from urllib.parse import urlencode
    from fastapi import HTTPException
    from fastapi.responses import RedirectResponse
    from pydantic import ValidationError
    from app.features.agent.services.completion import complete_quiz_skill
    from app.features.agent.errors import PracticeError
    from app.features.agent.schemas import ReadinessQuizCompletionReference

    form = await request.form()
    try:
        reference = ReadinessQuizCompletionReference.model_validate({
            "result_id": result_id,
            "goal_id": form.get("goal_id"),
            "skill_id": form.get("skill_id"),
            "step_incarnation": form.get("step_incarnation"),
        })
        completed = complete_quiz_skill(session, graph, reference)
    except ValidationError as error:
        raise HTTPException(status_code=422, detail="This quiz result is unavailable. Reload Coach and try again.") from error
    except PracticeError as error:
        raise HTTPException(status_code=409, detail=str(error)) from error
    return RedirectResponse("/ai-learning-coach/readiness-quiz?" + urlencode({"completed_skill": completed}), status_code=303)


async def practice_response(request: Request, session: Session, graph: SkillGraph, provider) -> Response:
    from fastapi.responses import RedirectResponse
    from app.features.agent.services.practice import create_practice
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
    from app.features.agent.services.tasks import set_task_completion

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
    from app.features.agent.services.completion import complete_practice_skill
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
