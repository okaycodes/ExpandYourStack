from sqlalchemy import CheckConstraint, ForeignKey, ForeignKeyConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.features.skill_profile.schemas import Proficiency


class LearnerProfile(Base):
    __tablename__ = "learner_profiles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement="ignore_fk")
    __table_args__ = (ForeignKeyConstraint(
        ["active_goal_id", "id"], ["goals.id", "goals.learner_profile_id"],
        name="fk_profile_active_owned_goal",
    ),)
    active_goal_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    skills: Mapped[list["ProfileSkill"]] = relationship(
        back_populates="profile",
        cascade="all, delete-orphan",
        order_by="ProfileSkill.skill_id",
    )


class ProfileSkill(Base):
    __tablename__ = "profile_skills"
    __table_args__ = (
        CheckConstraint(
            "proficiency_level IN ("
            + ", ".join(repr(level.value) for level in Proficiency)
            + ")",
            name="ck_profile_skills_proficiency_level",
        ),
        CheckConstraint(
            "years_experience >= 0",
            name="ck_profile_skills_nonnegative_years",
        ),
    )

    profile_id: Mapped[int] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        primary_key=True,
    )
    skill_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    proficiency_level: Mapped[str] = mapped_column(String(20), nullable=False)
    years_experience: Mapped[int] = mapped_column(Integer, nullable=False)
    profile: Mapped[LearnerProfile] = relationship(back_populates="skills")
