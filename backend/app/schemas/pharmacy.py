from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional

class PharmacyBase(BaseModel):
    name: str = Field(..., max_length=255, description="Name of the pharmacy")
    latitude: float = Field(..., ge=-90.0, le=90.0, description="Latitude coordinate")
    longitude: float = Field(..., ge=-180.0, le=180.0, description="Longitude coordinate")
    address: Optional[str] = Field(None, description="Physical address of the pharmacy")
    phone: Optional[str] = Field(None, max_length=50, description="Contact phone number")

class PharmacyCreate(PharmacyBase):
    pass

class PharmacyResponse(PharmacyBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    created_at: datetime

class PharmacyNearbyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    latitude: float
    longitude: float
    address: Optional[str]
    phone: Optional[str]
    stock_count: int
    distance: float
    distance_unit: str
