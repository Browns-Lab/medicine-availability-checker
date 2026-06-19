# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db  
from app.models import Medicine
from app.schemas import MedicineResponse

router = APIRouter(prefix="/medicines", tags=["medicines"])

@router.get("/search", response_model=List[MedicineResponse])
def search_medicines(
    q: str = Query(..., min_length=1, description="Search query for medicine name or generic name"),
    db: Session = Depends(get_db)
):
    """
    Search for medicines by name or generic name (case-insensitive partial match).
    """
    results = db.query(Medicine).filter(
        (Medicine.name.ilike(f"%{q}%")) | (Medicine.generic_name.ilike(f"%{q}%"))
    ).all()
    return results
