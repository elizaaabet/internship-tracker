
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.company import Company
from app.schemas.company import CompanyCreate


class CompanyService:

    def __init__(self, db: Session):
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
