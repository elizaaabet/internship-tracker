import csv
from io import StringIO

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.application import Application


class ExportService:
    """CSV for spreadsheet use; values are escaped rather than emitted as formulas."""

    def __init__(self, db: Session) -> None:
        self.db = db

    @staticmethod
    def _cell(value: str | int | None) -> str | int:
        if value is None:
            return ""
        if isinstance(value, str):
            # Also account for leading whitespace and control characters.
            if value.lstrip().startswith(("=", "+", "-", "@", "＝", "＋", "－", "＠")) or value.startswith(("\t", "\r", "\n")):
                return "'" + value
        return value

    def applications_csv(self) -> bytes:
        stream = StringIO(newline="")
        writer = csv.writer(stream, delimiter=";", quoting=csv.QUOTE_ALL)
        writer.writerow(["Компания", "Вакансия", "Статус", "Приоритет", "Избранное",
                         "Зарплата от", "Зарплата до", "Валюта", "Город",
                         "Формат", "Дата отклика", "Дедлайн", "Ссылка", "Описание"])
        applications = self.db.scalars(
            select(Application).options(joinedload(Application.company))
            .order_by(Application.id)
        ).all()
        for item in applications:
            row = [item.company.name, item.title, item.status.value, item.priority.value,
                   "Да" if item.is_favorite else "Нет", item.salary_min, item.salary_max,
                   item.currency, item.location, item.employment_type,
                   item.applied_at.isoformat() if item.applied_at else None,
                   item.deadline.isoformat() if item.deadline else None,
                   item.job_url, item.description]
            writer.writerow([self._cell(value) for value in row])
        return stream.getvalue().encode("utf-8-sig")
