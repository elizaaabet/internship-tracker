
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.interview import Interview
from app.schemas.interview import InterviewCreate, InterviewUpdate


class InterviewService:
    """Управляет расписанием собеседований и их результатами."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_interview(self, data: InterviewCreate) -> Interview | None:

        application = self.db.get(
            Application, data.application_id
        )

        if application is None:
            return None

        interview = Interview(**data.model_dump())

        self.db.add(interview)
        self.db.commit()
        self.db.refresh(interview)

        return interview

    def get_interviews(self, application_id: int | None = None) -> list[Interview]:

        query = select(Interview)

        if application_id is not None:
            query = query.where(
                Interview.application_id == application_id
            )

        query = query.order_by(Interview.scheduled_at)

        return list(self.db.scalars(query).all())

    def update_interview(self, interview_id: int, data: InterviewUpdate) -> Interview | None:

        interview = self.db.get(Interview, interview_id)

        if interview is None:
            return None

        for key, value in data.model_dump().items():
            setattr(interview, key, value)

        self.db.commit()
        self.db.refresh(interview)

        return interview

    def delete_interview(self, interview_id: int) -> bool:

        interview = self.db.get(Interview, interview_id)

        if interview is None:
            return False

        self.db.delete(interview)
        self.db.commit()

        return True
