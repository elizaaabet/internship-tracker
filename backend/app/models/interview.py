
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum as SQLAlchemyEnum,
    ForeignKey,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.enums import InterviewStage, InterviewOutcome


class Interview(Base):
    __tablename__ = "interviews"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    application_id: Mapped[int] = mapped_column(
        ForeignKey("applications.id"),
        nullable=False
    )

    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    stage: Mapped[InterviewStage] = mapped_column(
        SQLAlchemyEnum(
            InterviewStage,
            name="interview_stage",
            values_callable=lambda enum_cls: [
                item.value for item in enum_cls
            ]
        ),
        default=InterviewStage.OTHER,
        nullable=False
    )

    outcome: Mapped[InterviewOutcome] = mapped_column(
        SQLAlchemyEnum(
            InterviewOutcome,
            name="interview_outcome",
            values_callable=lambda enum_cls: [
                item.value for item in enum_cls
            ]
        ),
        default=InterviewOutcome.PLANNED,
        nullable=False
    )

    meeting_link: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    application: Mapped["Application"] = relationship(
        back_populates="interviews"
    )
