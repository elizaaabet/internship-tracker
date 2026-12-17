"""Проверка бизнес-логики аналитики отдельно от HTTP-слоя."""

from datetime import date
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.company import Company
from app.services.analytics_service import AnalyticsService


def test_analytics_week_boundaries(test_engine):
    from datetime import datetime

    with Session(test_engine) as db:
        company = Company(name="Analytics")
        db.add(company)
        db.flush()
        for title, day in [
            ("Old", datetime(2026, 9, 27)),
            ("First day", datetime(2026, 9, 28)),
            ("Current week", datetime(2026, 12, 14)),
            ("Today", datetime(2026, 12, 17)),
            ("Future", datetime(2026, 12, 18)),
        ]:
            db.add(Application(company_id=company.id, title=title, applied_at=day))
        db.commit()

        result = AnalyticsService(db).get_analytics(today=date(2026, 12, 17))

    weeks = result["weekly_applications"]
    assert len(weeks) == 12
    assert weeks[0] == {"week": "2026-09-28", "count": 1}
    assert weeks[-1] == {"week": "2026-12-14", "count": 2}
    assert sum(week["count"] for week in weeks) == 3
    assert result["outside_chart_period"] == 2
    assert result["unknown_application_dates"] == 0
    assert result["funnel"]["applied"] == 5
    assert result["interview_conversion"] == 0


def test_status_change_rolls_back_if_commit_fails(test_engine):
    from unittest.mock import patch

    import pytest
    from sqlalchemy import select

    from app.models.enums import ApplicationStatus
    from app.models.status_history import StatusHistory
    from app.services.application_service import ApplicationService

    with Session(test_engine) as db:
        company = Company(name="Rollback Company")
        db.add(company)
        db.flush()
        application = Application(company_id=company.id, title="Intern")
        db.add(application)
        db.commit()
        application_id = application.id

        # Имитируем ошибку записи, не повреждая настоящую базу.
        with patch.object(db, "commit", side_effect=RuntimeError("Commit failed")), \
                patch.object(db, "rollback", wraps=db.rollback) as rollback:
            with pytest.raises(RuntimeError, match="Commit failed"):
                ApplicationService(db).update_status(application_id, ApplicationStatus.APPLIED)
            rollback.assert_called_once()

        assert db.get(Application, application_id).status == ApplicationStatus.SAVED
        assert db.scalars(select(StatusHistory)).all() == []
