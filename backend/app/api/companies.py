
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.schemas.company import CompanyCreate, CompanyRead
from app.services.company_service import CompanyService


router = APIRouter(
    prefix="/companies",
    tags=["Companies"]
)


@router.post("/", response_model=CompanyRead, status_code=status.HTTP_201_CREATED)
def create_company(
    data: CompanyCreate,
    db: Session = Depends(get_db)
):
    service = CompanyService(db)

    try:
        return service.create_company(data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Company with this name already exists"
        )


@router.get("/", response_model=list[CompanyRead])
def get_companies(db: Session = Depends(get_db)):
    service = CompanyService(db)
    return service.get_companies()


@router.get("/{company_id}", response_model=CompanyRead)
def get_company(
    company_id: int,
    db: Session = Depends(get_db)
):
    service = CompanyService(db)
    company = service.get_company(company_id)

    if company is None:
        raise HTTPException(
            status_code=404,
            detail="Company not found"
        )

    return company
