import csv
from io import StringIO

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.application import Application


class ExportService:
    def __init__(self, db: Session) -> None:
        self.db = db

    @staticmethod
    def _cell(value: str | int | None) -> str | int:
        if value is None:
            return ""
        if isinstance(value, str):
            # Excel не должен воспринимать пользовательский текст как формулу.
            formula_prefixes = ("=", "+", "-", "@", "＝", "＋", "－", "＠")
            starts_with_formula = value.lstrip().startswith(formula_prefixes)
            starts_with_control = value.startswith(("\t", "\r", "\n"))
            if starts_with_formula or starts_with_control:
                return "'" + value
        return value

    def applications_csv(self) -> bytes:
        stream = StringIO(newline="")
        writer = csv.writer(stream, delimiter=";", quoting=csv.QUOTE_ALL)
        headers = [
            "Компания", "Вакансия", "Статус", "Приоритет", "Избранное",
            "Зарплата от", "Зарплата до", "Валюта", "Город", "Формат",
            "Дата отклика", "Дедлайн", "Ссылка", "Описание",
        ]
        writer.writerow(headers)
        applications = self.db.scalars(
            select(Application).options(joinedload(Application.company))
            .order_by(Application.id)
        ).all()
        for application in applications:
            row = [
                application.company.name,
                application.title,
                application.status.value,
                application.priority.value,
                "Да" if application.is_favorite else "Нет",
                application.salary_min,
                application.salary_max,
                application.currency,
                application.location,
                application.employment_type,
                application.applied_at.isoformat() if application.applied_at else None,
                application.deadline.isoformat() if application.deadline else None,
                application.job_url,
                application.description,
            ]
            writer.writerow([self._cell(value) for value in row])
        return stream.getvalue().encode("utf-8-sig")
