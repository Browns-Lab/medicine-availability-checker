from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime

class InventoryUpdate(BaseModel):
    pharmacy_id: int = Field(..., gt=0, description="ID of the pharmacy")
    medicine_id: int = Field(..., gt=0, description="ID of the medicine")
    stock_count: int = Field(..., ge=0, description="New stock count (must be non-negative)")

class InventoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    pharmacy_id: int
    medicine_id: int
    stock_count: int
    last_updated: datetime
