
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.application import Application
from app.schemas.company import CompanyCreate


class CompanyService:
    """Работает со справочником компаний и защищает связанные вакансии."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_company(self, data: CompanyCreate) -> Company:
        company = Company(**data.model_dump())

        self.db.add(company)
        self.db.commit()
        self.db.refresh(company)

        return company

    def get_companies(self) -> list[Company]:
        query = select(Company).order_by(Company.name)

        return list(self.db.scalars(query).all())

    def get_company(self, company_id: int) -> Company | None:
        return self.db.get(Company, company_id)


    def update_company(self, company_id: int, data: CompanyCreate) -> Company | None:
        company = self.db.get(Company, company_id)
        if company is None:
            return None
        for key, value in data.model_dump().items():
            setattr(company, key, value)
        self.db.commit()
        self.db.refresh(company)
        return company

    def delete_company(self, company_id: int) -> bool:
        company = self.db.get(Company, company_id)
        if company is None:
            return False
        linked = self.db.scalar(select(func.count()).select_from(Application)
                                .where(Application.company_id == company_id))
        if linked:
            raise ValueError("Сначала перенесите или удалите связанные вакансии")
        self.db.delete(company)
        self.db.commit()
        return True
