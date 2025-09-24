from pydantic import BaseModel
from typing import Optional
from datetime import time

class PickupPointBase(BaseModel):
    name: str
    address: str
    latitude: float
    longitude: float
    capacity: int = 100
    description: Optional[str] = None
    contact_phone: Optional[str] = None
    opening_time: Optional[time] = None
    closing_time: Optional[time] = None

class PickupPointCreate(PickupPointBase):
    pass

class PickupPointUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    capacity: Optional[int] = None
    description: Optional[str] = None
    contact_phone: Optional[str] = None
    opening_time: Optional[time] = None
    closing_time: Optional[time] = None
    is_active: Optional[bool] = None

class PickupPointResponse(PickupPointBase):
    id: int
    current_packages: int
    is_active: bool

    class Config:
        from_attributes = True

class PickupPointSearch(BaseModel):
    latitude: float
    longitude: float
    radius_km: float = 10.0