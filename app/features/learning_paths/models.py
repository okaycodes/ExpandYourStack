from sqlalchemy import ForeignKey, UniqueConstraint, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class LearningPath(Base):
    __tablename__ = "learning_paths"

    id: Mapped[int] = mapped_column(primary_key=True)
    goal_id: Mapped[int] = mapped_column(
        ForeignKey("goals.id", ondelete="CASCADE"), unique=True
    )


class LearningPathStep(Base):
    __tablename__ = "learning_path_steps"
    __table_args__ = (UniqueConstraint("path_id", "skill_id"), UniqueConstraint("id", "incarnation"))

    id: Mapped[int] = mapped_column(primary_key=True)
    path_id: Mapped[int] = mapped_column(
        ForeignKey("learning_paths.id", ondelete="CASCADE")
    )
    skill_id: Mapped[int]

    incarnation: Mapped[str] = mapped_column(server_default=text("(lower(hex(randomblob(16))))"))
