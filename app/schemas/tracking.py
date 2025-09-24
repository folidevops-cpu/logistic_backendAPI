from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class ShipmentStatusHistoryBase(BaseModel):
    status: str
    location_id: Optional[int] = None
    notes: Optional[str] = None

class ShipmentStatusHistoryCreate(ShipmentStatusHistoryBase):
    shipment_id: int

class ShipmentStatusHistoryResponse(ShipmentStatusHistoryBase):
    id: int
    shipment_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class TrackingResponse(BaseModel):
    tracking_number: str
    current_status: str
    status_history: List[ShipmentStatusHistoryResponse]
    estimated_delivery: Optional[datetime] = None

class TrackingUpdate(BaseModel):
    status: str
    location_id: Optional[int] = None
    notes: Optional[str] = None