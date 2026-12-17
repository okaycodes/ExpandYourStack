from datetime import datetime, timezone
from sqlalchemy import Text
from sqlalchemy import ForeignKey, ForeignKeyConstraint, UniqueConstraint, CheckConstraint, false
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class PracticeChallenge(Base):
    __tablename__ = "practice_challenges"
    __table_args__ = (
        CheckConstraint("estimated_minutes > 0"),
        ForeignKeyConstraint(["step_id", "step_incarnation"],
            ["learning_path_steps.id", "learning_path_steps.incarnation"], ondelete="CASCADE"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int]
    step_incarnation: Mapped[str]
    title: Mapped[str]
    introduction: Mapped[str]
    expected_outcome: Mapped[str]
    estimated_minutes: Mapped[int]
    fallback_reason: Mapped[str | None]
    source: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


class ChallengeTask(Base):
    __tablename__ = "challenge_tasks"
    __table_args__ = (UniqueConstraint("challenge_id", "position"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    challenge_id: Mapped[int] = mapped_column(ForeignKey("practice_challenges.id", ondelete="CASCADE"))
    position: Mapped[int]
    instruction: Mapped[str]
    done: Mapped[bool] = mapped_column(default=False, server_default=false())


class ReadinessQuiz(Base):
    __tablename__ = "readiness_quizzes"
    __table_args__ = (ForeignKeyConstraint(
        ["step_id", "step_incarnation"],
        ["learning_path_steps.id", "learning_path_steps.incarnation"],
        ondelete="CASCADE",
    ),)
    id: Mapped[int] = mapped_column(primary_key=True)
    step_id: Mapped[int]
    step_incarnation: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
    submission_json: Mapped[str | None] = mapped_column(Text, nullable=True)


class ReadinessQuizQuestion(Base):
    __tablename__ = "readiness_quiz_questions"
    __table_args__ = (UniqueConstraint("quiz_id", "position"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("readiness_quizzes.id", ondelete="CASCADE"))
    position: Mapped[int]
    level: Mapped[str]
    prompt: Mapped[str]
    options_json: Mapped[str]
    correct_option: Mapped[str]
    explanation: Mapped[str]


class ReadinessQuizResult(Base):
    __tablename__ = "readiness_quiz_results"
    __table_args__ = (UniqueConstraint("quiz_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    quiz_id: Mapped[int] = mapped_column(ForeignKey("readiness_quizzes.id", ondelete="CASCADE"))
    answers_json: Mapped[str] = mapped_column(Text)
    total_correct: Mapped[int]
    level_scores_json: Mapped[str] = mapped_column(Text)
    ready: Mapped[bool]
    submitted_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
