import asyncio
import json
import re

from openai import OpenAIError
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.features.agent.models import ReadinessQuiz, ReadinessQuizQuestion, ReadinessQuizResult
from app.features.agent.providers.quiz import QuizCredentialsUnavailable, QuizProvider
from app.features.agent.schemas import (
    PracticeSkillContext,
    ReadinessQuizContent,
    ReadinessQuizContext,
)
from app.features.learning_paths.service import get_saved_step_context, saved_step_context_exists
from app.features.progress import get_current_learning_path
from app.features.skill_catalog import SkillGraph
from app.features.skill_profile.service import get_learner_profile_view


class ReadinessQuizError(Exception):
    pass


def submit_quiz_answers(session: Session, quiz_id: int, answers: dict[str, str]) -> None:
    from sqlalchemy import select

    quiz = session.get(ReadinessQuiz, quiz_id)
    if quiz is None or quiz.submission_json is not None:
        raise ReadinessQuizError("This quiz is no longer available for submission.")
    if any(not re.fullmatch(r"answer_(?:[1-9]|1[0-9]|20)", key) or value not in {"A", "B", "C", "D"}
           for key, value in answers.items()):
        raise ReadinessQuizError("Quiz answers are invalid. Reload the quiz and try again.")
    questions = tuple(session.scalars(select(ReadinessQuizQuestion).where(
        ReadinessQuizQuestion.quiz_id == quiz_id
    ).order_by(ReadinessQuizQuestion.position)))
    if len(questions) != 20:
        raise ReadinessQuizError("This quiz is unavailable. Reload Coach and try again.")
    normalized = {str(index): answers.get(f"answer_{index}") for index in range(1, 21)}
    level_correct = {level: 0 for level in ("Basic", "Intermediate", "Advanced", "Expert")}
    total_correct = 0
    for position, question in enumerate(questions, 1):
        if normalized[str(position)] == question.correct_option:
            total_correct += 1
            level_correct[question.level] += 1
    level_scores = {level: correct * 20 for level, correct in level_correct.items()}
    ready = total_correct * 5 >= 70 and all(score >= 60 for score in level_scores.values())
    quiz.submission_json = json.dumps(normalized)
    session.add(ReadinessQuizResult(
        quiz_id=quiz.id,
        answers_json=json.dumps(normalized),
        total_correct=total_correct,
        level_scores_json=json.dumps(level_scores),
        ready=ready,
    ))
    session.commit()


async def generate_readiness_quiz(session: Session, graph: SkillGraph, provider: QuizProvider) -> bool:
    profile = get_learner_profile_view(session, graph)
    active = get_current_learning_path(session, graph, profile=profile).active_step
    if active is None:
        raise ReadinessQuizError("There is no Active step for a readiness quiz.")
    origin = get_saved_step_context(session, profile.active_goal_id, active.skill.id)
    if origin is None:
        raise ReadinessQuizError("This Learning path step is unavailable. Reload Coach and try again.")
    context = ReadinessQuizContext(
        goal=profile.goal,
        active_skill=active.skill.name,
        held_skills=[
            PracticeSkillContext(
                name=item.skill.name,
                proficiency=item.proficiency_level,
                years_experience=item.years_experience,
            )
            for item in profile.skills
        ],
    )
    session.rollback()
    try:
        async with asyncio.timeout(60):
            raw = await provider.generate_quiz(context)
        content = ReadinessQuizContent.model_validate(raw)
    except (QuizCredentialsUnavailable, TimeoutError, OpenAIError, OSError, ValueError) as error:
        raise ReadinessQuizError("Could not generate quiz. Please try again.") from error
    if not saved_step_context_exists(session, origin):
        session.rollback()
        return True
    try:
        quiz = ReadinessQuiz(step_id=origin.step_id, step_incarnation=origin.incarnation)
        session.add(quiz)
        session.flush()
        session.add_all(
            ReadinessQuizQuestion(
                quiz_id=quiz.id,
                position=position,
                level=question.level,
                prompt=question.prompt,
                options_json=json.dumps(question.options),
                correct_option=question.correct_option,
                explanation=question.explanation,
            )
            for position, question in enumerate(content.questions, 1)
        )
        session.commit()
        current = get_learner_profile_view(session, graph)
        current_active = get_current_learning_path(session, graph, profile=current).active_step
        return current != profile or current_active is None or current_active.skill.id != active.skill.id
    except SQLAlchemyError as error:
        session.rollback()
        raise ReadinessQuizError("Could not save readiness quiz. Please try again.") from error
