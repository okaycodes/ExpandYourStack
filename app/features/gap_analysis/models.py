from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class GoalRequirementSet(Base):
    __tablename__ = "goal_requirement_sets"

    goal_id: Mapped[int] = mapped_column(
        ForeignKey("goals.id", ondelete="CASCADE"), primary_key=True
    )
    goal_skills: Mapped[list["GoalSkill"]] = relationship(
        back_populates="requirement_set",
        cascade="all, delete-orphan",
        order_by="GoalSkill.skill_id",
    )


class GoalSkill(Base):
    __tablename__ = "goal_skills"

    goal_id: Mapped[int] = mapped_column(
        ForeignKey("goal_requirement_sets.goal_id", ondelete="CASCADE"),
        primary_key=True,
    )
    skill_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    requirement_set: Mapped[GoalRequirementSet] = relationship(
        back_populates="goal_skills"
    )
