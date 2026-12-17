from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_database_session
from app.features.agent.responses import learning_coach_response
from app.features.skill_catalog import SkillGraph, get_skill_graph

from app.features.agent.dependencies import get_practice_provider
from app.features.agent.providers.practice import PracticeProvider
from app.features.agent.dependencies import get_quiz_provider
from app.features.agent.providers.quiz import QuizProvider

router = APIRouter()


@router.post("/agent/challenges/{challenge_id}/complete", name="complete_coach_skill")
async def complete_coach_skill(
    challenge_id: str,
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    from app.features.agent.responses import coach_completion_response
    return await coach_completion_response(request, session, graph, challenge_id)


@router.post("/agent/tasks/{task_id}", name="save_task_completion")
async def save_task_completion(
    task_id: str,
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    from app.features.agent.responses import task_completion_response
    return await task_completion_response(request, session, graph, task_id)


@router.get("/ai-learning-coach", name="learning_coach")
def learning_coach(
    request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph),
) -> Response:
    return learning_coach_response(request, session, graph)


@router.get("/ai-learning-coach/readiness-quiz", name="readiness_quiz_page")
def readiness_quiz_page(request: Request,
    session: Session = Depends(get_database_session),
    graph: SkillGraph = Depends(get_skill_graph)) -> Response:
    return learning_coach_response(request, session, graph)


@router.post("/agent/practice", name="create_practice")
async def create_practice(request: Request,
                    session: Session = Depends(get_database_session),
                    graph: SkillGraph = Depends(get_skill_graph),
                    provider: PracticeProvider = Depends(get_practice_provider)) -> Response:
    from app.features.agent.responses import practice_response
    return await practice_response(request, session, graph, provider)


@router.post("/agent/readiness-quizzes", name="generate_readiness_quiz")
async def generate_quiz(request: Request,
                    session: Session = Depends(get_database_session),
                    graph: SkillGraph = Depends(get_skill_graph),
                    provider: QuizProvider = Depends(get_quiz_provider)) -> Response:
    from app.features.agent.responses import readiness_quiz_response
    return await readiness_quiz_response(request, session, graph, provider)


@router.post("/agent/readiness-quizzes/{quiz_id}/submit", name="submit_readiness_quiz")
async def submit_quiz(quiz_id: int, request: Request,
                    session: Session = Depends(get_database_session)) -> Response:
    from app.features.agent.responses import submit_readiness_quiz_response
    return await submit_readiness_quiz_response(request, session, quiz_id)


@router.post("/agent/readiness-quizzes/results/{result_id}/complete", name="complete_quiz_skill")
async def complete_quiz_skill(result_id: int, request: Request,
                    session: Session = Depends(get_database_session),
                    graph: SkillGraph = Depends(get_skill_graph)) -> Response:
    from app.features.agent.responses import quiz_completion_response
    return await quiz_completion_response(request, session, graph, result_id)
