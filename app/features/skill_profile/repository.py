from sqlalchemy import select
from sqlalchemy.orm import Session

from app.features.skill_profile.models import LearnerProfile


def get_learner_profile(session: Session) -> LearnerProfile | None:
    return session.scalar(
        select(LearnerProfile).order_by(LearnerProfile.id).limit(1)
    )


def save_learner_profile(session: Session, profile: LearnerProfile) -> None:
    session.add(profile)
    session.commit()
