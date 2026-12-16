from sqlalchemy import ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Goal(Base):
    __tablename__ = "goals"
    __table_args__ = (UniqueConstraint("id", "learner_profile_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    learner_profile_id: Mapped[int] = mapped_column(
        ForeignKey("learner_profiles.id", ondelete="CASCADE")
    )
    description: Mapped[str] = mapped_column(Text)
