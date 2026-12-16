
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.enums import InterviewStage, InterviewOutcome


class InterviewUpdate(BaseModel):
    scheduled_at: datetime
    stage: InterviewStage = InterviewStage.OTHER
    outcome: InterviewOutcome = InterviewOutcome.PLANNED

    meeting_link: str | None = None
    notes: str | None = None


class InterviewCreate(InterviewUpdate):
    application_id: int


class InterviewRead(InterviewCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
