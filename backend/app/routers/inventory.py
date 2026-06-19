# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db  
from app.models import Inventory, Pharmacy, Medicine
from app.schemas import InventoryUpdate, InventoryResponse

router = APIRouter(prefix="/inventory", tags=["inventory"])

@router.put("", response_model=InventoryResponse)
def update_inventory(
    payload: InventoryUpdate,
    db: Session = Depends(get_db)
):
    """
    Update the stock count of a medicine at a specific pharmacy.
    Creates the inventory record if it does not exist.
    """
    # Verify pharmacy exists
    pharmacy = db.query(Pharmacy).filter(Pharmacy.id == payload.pharmacy_id).first()
    if not pharmacy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Pharmacy with ID {payload.pharmacy_id} not found"
        )

    # Verify medicine exists
    medicine = db.query(Medicine).filter(Medicine.id == payload.medicine_id).first()
    if not medicine:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Medicine with ID {payload.medicine_id} not found"
        )

    # Upsert inventory record
    db_inventory = db.query(Inventory).filter(
        Inventory.pharmacy_id == payload.pharmacy_id,
        Inventory.medicine_id == payload.medicine_id
    ).first()

    if db_inventory:
        db_inventory.stock_count = payload.stock_count
    else:
        db_inventory = Inventory(
            pharmacy_id=payload.pharmacy_id,
            medicine_id=payload.medicine_id,
            stock_count=payload.stock_count
        )
        db.add(db_inventory)

    db.commit()
    db.refresh(db_inventory)
    return db_inventory
