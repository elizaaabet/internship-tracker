
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.company import Company
from app.schemas.application import ApplicationCreate

from app.models.enums import ApplicationStatus
from app.models.status_history import StatusHistory

class ApplicationService:

    def __init__(self, db: Session):
        self.db = db

    def create_application(
        self,
        data: ApplicationCreate
    ) -> Application | None:

        company = self.db.get(Company, data.company_id)

        if company is None:
            return None

        application = Application(**data.model_dump())

        self.db.add(application)
        self.db.commit()
        self.db.refresh(application)

        return application

    def get_applications(self) -> list[Application]:
        query = select(Application).order_by(
            Application.created_at.desc()
        )

        return list(self.db.scalars(query).all())

    def get_application(
        self,
        application_id: int
    ) -> Application | None:

        return self.db.get(Application, application_id)


    def update_status(
        self,
        application_id: int,
        new_status: ApplicationStatus,
        comment: str | None = None
    ) -> Application | None:

        application = self.db.get(Application, application_id)

        if application is None:
            return None

        old_status = application.status

        if old_status == new_status:
            return application

        history = StatusHistory(
            application_id=application_id,
            old_status=old_status,
            new_status=new_status,
            comment=comment
        )

        application.status = new_status
        self.db.add(history)

        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        self.db.refresh(application)

        return application

    def get_status_history(
        self,
        application_id: int
    ) -> list[StatusHistory] | None:

        application = self.db.get(Application, application_id)

        if application is None:
            return None

        query = (
            select(StatusHistory)
            .where(StatusHistory.application_id == application_id)
            .order_by(
                StatusHistory.changed_at.desc(),
                StatusHistory.id.desc()
            )
        )

        return list(self.db.scalars(query).all())
