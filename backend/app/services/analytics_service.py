from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.application import Application
from app.models.enums import ApplicationStatus, InterviewOutcome


class AnalyticsService:
    """Aggregate distinct tracked vacancies, not the number of status changes."""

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

    def get_analytics(self, today: date | None = None) -> dict:
        today = today or datetime.now(timezone.utc).date()
        start = self._week(today) - timedelta(weeks=11)
        weeks = {start + timedelta(weeks=i): 0 for i in range(12)}
        applications = self.db.scalars(
            select(Application).options(
                selectinload(Application.status_history),
                selectinload(Application.interviews)
            )
        ).all()
        counts = [0, 0, 0, 0]
        missing_dates = 0
        outside_period = 0
        for item in applications:
            statuses = {item.status}
            applied_dates = []
            for entry in item.status_history:
                statuses.update((entry.old_status, entry.new_status))
                if entry.new_status == ApplicationStatus.APPLIED:
                    applied_dates.append(entry.changed_at)
            rank = max((self.ranks.get(status, 0) for status in statuses), default=0)
            # An explicitly dated application or a non-cancelled interview is
            # evidence of an application even if intermediate statuses were skipped.
            if item.applied_at:
                rank = max(rank, 1)
            if any(i.outcome != InterviewOutcome.CANCELLED for i in item.interviews):
                rank = max(rank, 3)
            for i in range(rank):
                counts[i] += 1
            if rank == 0:
                continue
            applied_date = item.applied_at or (min(applied_dates) if applied_dates else None)
            if applied_date is None:
                missing_dates += 1
                continue
            week = self._week(applied_date.date())
            if week in weeks and applied_date.date() <= today:
                weeks[week] += 1
            else:
                outside_period += 1

        submitted, screening, interview, offer = counts

        def rate(numerator: int) -> float | None:
            return round(numerator * 100 / submitted, 1) if submitted else None

        return {
            "funnel": {"applied": submitted, "hr_screening": screening,
                       "interview": interview, "offer": offer},
            "interview_conversion": rate(interview),
            "offer_conversion": rate(offer),
            "weekly_applications": [{"week": start.isoformat(), "count": n}
                                    for start, n in weeks.items()],
            "unknown_application_dates": missing_dates,
            "outside_chart_period": outside_period,
        }
