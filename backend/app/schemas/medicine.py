from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional

class MedicineBase(BaseModel):
    name: str = Field(..., max_length=255, description="Name of the medicine")
    generic_name: str = Field(..., max_length=255, description="Generic name of the active ingredient")
    manufacturer: str = Field(..., max_length=255, description="Manufacturer of the medicine")

class MedicineCreate(MedicineBase):
    pass

class MedicineResponse(MedicineBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
