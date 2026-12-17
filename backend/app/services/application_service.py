
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.company import Company
from app.models.enums import ApplicationStatus
from app.models.status_history import StatusHistory
from app.schemas.application import ApplicationCreate, ApplicationUpdate, ApplicationPreferencesUpdate


class ApplicationService:
    """Управляет вакансиями и историей изменения их статусов."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_application(self, data: ApplicationCreate) -> Application | None:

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

    def get_application(self, application_id: int) -> Application | None:

        return self.db.get(Application, application_id)

    def update_application(
        self,
        application_id: int,
        data: ApplicationUpdate
    ) -> Application | None:

        application = self.db.get(Application, application_id)

        if application is None:
            return None

        company = self.db.get(Company, data.company_id)

        if company is None:
            raise ValueError("Компания не найдена")

        # Старые клиенты могут не передавать новые поля при обычном редактировании.
        omitted = {"priority", "is_favorite"} - data.model_fields_set
        for key, value in data.model_dump(exclude=omitted).items():
            setattr(application, key, value)

        self.db.commit()
        self.db.refresh(application)

        return application

    def update_preferences(self, application_id: int, data: ApplicationPreferencesUpdate) -> Application | None:
        application = self.db.get(Application, application_id)
        if application is None:
            return None
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(application, key, value)
        self.db.commit()
        self.db.refresh(application)
        return application

    def delete_application(self, application_id: int) -> bool:

        application = self.db.get(Application, application_id)

        if application is None:
            return False

        self.db.delete(application)
        self.db.commit()

        return True

    def update_status(
        self,
        application_id: int,
        new_status: ApplicationStatus,
        comment: str | None = None
    ) -> Application | None:
        """Атомарно меняет статус и сохраняет запись истории."""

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

    def get_status_history(self, application_id: int) -> list[StatusHistory] | None:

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
