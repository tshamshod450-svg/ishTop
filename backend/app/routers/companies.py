from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import require_roles
from app.models import Company, User, UserRole
from app.schemas_jobs import CompanyIn, CompanyOut

router = APIRouter(prefix="/companies", tags=["Kompaniya"])


@router.get("/me", response_model=CompanyOut)
def get_my_company(
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    company = db.scalar(select(Company).where(Company.owner_id == user.id))
    if company is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kompaniya profili hali yaratilmagan")
    return company


@router.put("/me", response_model=CompanyOut)
def save_my_company(
    data: CompanyIn,
    user: User = Depends(require_roles(UserRole.employer)),
    db: Session = Depends(get_db),
):
    """Kompaniya profili boʻlmasa yaratadi, boʻlsa yangilaydi."""
    company = db.scalar(select(Company).where(Company.owner_id == user.id))
    if company is None:
        company = Company(owner_id=user.id, **data.model_dump())
        db.add(company)
    else:
        for key, value in data.model_dump().items():
            setattr(company, key, value)

    db.commit()
    db.refresh(company)
    return company