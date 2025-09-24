from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.shipment import ShipmentStatus

class ShipmentBase(BaseModel):
    pickup_point_id: int
    dropoff_point_id: int
    weight: float
    dimensions_length: Optional[float] = None
    dimensions_width: Optional[float] = None
    dimensions_height: Optional[float] = None
    description: Optional[str] = None

class ShipmentCreate(ShipmentBase):
    receiver_name: Optional[str] = None
    receiver_email: Optional[EmailStr] = None
    receiver_phone: Optional[str] = None

class ShipmentUpdate(BaseModel):
    status: Optional[ShipmentStatus] = None
    pickup_code: Optional[str] = None
    delivery_code: Optional[str] = None
    estimated_delivery: Optional[datetime] = None

class ShipmentResponse(ShipmentBase):
    id: int
    tracking_number: str
    sender_id: int
    receiver_id: Optional[int] = None
    price: float
    status: ShipmentStatus
    receiver_name: Optional[str] = None
    receiver_email: Optional[str] = None
    receiver_phone: Optional[str] = None
    pickup_code: Optional[str] = None
    delivery_code: Optional[str] = None
    estimated_delivery: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PriceCalculation(BaseModel):
    pickup_point_id: int
    dropoff_point_id: int
    weight: float

class PriceResponse(BaseModel):
    price: float
    distance_km: float
    weight_factor: float
    base_price: float