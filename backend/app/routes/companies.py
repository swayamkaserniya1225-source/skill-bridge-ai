from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Company
from ..services.company_profile import get_company_profile

router = APIRouter(prefix="/api/v1/companies", tags=["companies"])


@router.get("")
def search(q: str = "", limit: int = 20, db: Session = Depends(get_db)):
    query = db.query(Company)
    if q.strip():
        query = query.filter(Company.name.ilike(f"%{q.strip()}%"))
    rows = query.limit(limit).all()
    # allow any typed company name even if not in directory (still analysable)
    return {"companies": [{"id": c.id, "name": c.name} for c in rows], "q": q}


@router.get("/{company_id}/profile")
def company_profile(company_id: int, role: str, db: Session = Depends(get_db)):
    c = db.get(Company, company_id)
    name = c.name if c else "Custom company"
    return get_company_profile(name, role)
