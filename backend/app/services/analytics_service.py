from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.application import Application
from app.models.enums import ApplicationStatus, InterviewOutcome


class AnalyticsService:
    ranks = {
        ApplicationStatus.SAVED: 0,
        ApplicationStatus.APPLIED: 1,
        ApplicationStatus.HR_SCREENING: 2,
        ApplicationStatus.INTERVIEW: 3,
        ApplicationStatus.OFFER: 4,
    }

    def __init__(self, db: Session) -> None:
        self.db = db

    @staticmethod
    def _week(day: date) -> date:
        return day - timedelta(days=day.weekday())

    def _application_progress(
        self, application: Application
    ) -> tuple[int, datetime | None]:
        rank = self.ranks.get(application.status, 0)
        first_applied_at = None

        # Смотрим всю историю, чтобы отказ не скрывал пройденные этапы.
        for entry in application.status_history:
            rank = max(
                rank,
                self.ranks.get(entry.old_status, 0),
                self.ranks.get(entry.new_status, 0),
            )
            if entry.new_status == ApplicationStatus.APPLIED:
                if first_applied_at is None or entry.changed_at < first_applied_at:
                    first_applied_at = entry.changed_at

        if application.applied_at:
            rank = max(rank, 1)
        if any(interview.outcome != InterviewOutcome.CANCELLED
               for interview in application.interviews):
            rank = max(rank, 3)

        return rank, application.applied_at or first_applied_at

    def get_analytics(self, today: date | None = None) -> dict:
        if today is None:
            today = datetime.now(timezone.utc).date()

        start = self._week(today) - timedelta(weeks=11)
        weeks = {start + timedelta(weeks=i): 0 for i in range(12)}
        query = select(Application).options(
            selectinload(Application.status_history),
            selectinload(Application.interviews),
        )
        applications = self.db.scalars(query).all()

        funnel = {"applied": 0, "hr_screening": 0, "interview": 0, "offer": 0}
        missing_dates = 0
        outside_period = 0

        for application in applications:
            rank, applied_at = self._application_progress(application)

            if rank == 0:
                continue

            funnel["applied"] += 1
            if rank >= 2:
                funnel["hr_screening"] += 1
            if rank >= 3:
                funnel["interview"] += 1
            if rank >= 4:
                funnel["offer"] += 1

            if applied_at is None:
                missing_dates += 1
                continue

            applied_day = applied_at.date()
            week = self._week(applied_day)
            if week in weeks and applied_day <= today:
                weeks[week] += 1
            else:
                outside_period += 1

        interview_conversion = None
        offer_conversion = None
        submitted = funnel["applied"]
        if submitted:
            interview_conversion = round(funnel["interview"] * 100 / submitted, 1)
            offer_conversion = round(funnel["offer"] * 100 / submitted, 1)

        return {
            "funnel": funnel,
            "interview_conversion": interview_conversion,
            "offer_conversion": offer_conversion,
            "weekly_applications": [
                {"week": week.isoformat(), "count": count}
                for week, count in weeks.items()
            ],
            "unknown_application_dates": missing_dates,
            "outside_chart_period": outside_period,
        }
