from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.ticket import TicketStatus, TicketPriority, TicketCategory

class TicketBase(BaseModel):
    title: str
    description: str
    category: TicketCategory = TicketCategory.GENERAL
    priority: TicketPriority = TicketPriority.MEDIUM
    shipment_id: Optional[int] = None

class TicketCreate(TicketBase):
    pass

class TicketUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[TicketCategory] = None
    priority: Optional[TicketPriority] = None
    status: Optional[TicketStatus] = None
    assigned_to_id: Optional[int] = None
    admin_notes: Optional[str] = None
    resolution: Optional[str] = None

class TicketResponse(TicketBase):
    id: int
    status: TicketStatus
    customer_id: int
    assigned_to_id: Optional[int] = None
    admin_notes: Optional[str] = None
    resolution: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    # Customer info
    customer_name: Optional[str] = None
    customer_email: Optional[str] = None
    
    # Assigned admin info
    assigned_to_name: Optional[str] = None
    
    # Shipment info (if related)
    shipment_tracking_number: Optional[str] = None

    class Config:
        from_attributes = True

class TicketListResponse(BaseModel):
    id: int
    title: str
    status: TicketStatus
    priority: TicketPriority
    category: TicketCategory
    customer_name: str
    assigned_to_name: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class TicketStatusUpdate(BaseModel):
    status: TicketStatus
    admin_notes: Optional[str] = None
    resolution: Optional[str] = None

class TicketAssignment(BaseModel):
    assigned_to_id: int
    admin_notes: Optional[str] = None