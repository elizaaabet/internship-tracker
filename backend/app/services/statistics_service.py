
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.company import Company
from app.models.interview import Interview
from app.models.enums import ApplicationStatus


class StatisticsService:
    """Считает агрегированные показатели по текущим статусам."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_statistics(self) -> dict[str, int | dict[str, int]]:

        total_applications = self.db.scalar(
            select(func.count()).select_from(Application)
        )

        total_companies = self.db.scalar(
            select(func.count()).select_from(Company)
        )

        total_interviews = self.db.scalar(
            select(func.count()).select_from(Interview)
        )

        query = select(
            Application.status,
            func.count(Application.id)
        ).group_by(Application.status)

        rows = self.db.execute(query).all()

        by_status = {
            status.value: 0
            for status in ApplicationStatus
        }

        for status, count in rows:
            by_status[status.value] = count

        return {
            "total_applications": total_applications,
            "total_companies": total_companies,
            "total_interviews": total_interviews,
            "total_offers": by_status["offer"],
            "by_status": by_status
        }
