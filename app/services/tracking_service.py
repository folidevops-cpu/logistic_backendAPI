from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.shipment_status import ShipmentStatusHistory
from app.schemas.tracking import TrackingResponse, ShipmentStatusHistoryResponse
from app.crud.shipment import shipment as crud_shipment

def create_status_history(
    db: Session,
    shipment_id: int,
    status: str,
    location_id: Optional[int] = None,
    notes: Optional[str] = None
) -> ShipmentStatusHistory:
    """Create a new status history entry"""
    status_entry = ShipmentStatusHistory(
        shipment_id=shipment_id,
        status=status,
        location_id=location_id,
        notes=notes
    )
    db.add(status_entry)
    db.commit()
    db.refresh(status_entry)
    return status_entry

def get_shipment_tracking(db: Session, tracking_number: str) -> Optional[TrackingResponse]:
    """Get tracking information for a shipment"""
    shipment = crud_shipment.get_by_tracking_number(db, tracking_number=tracking_number)
    if not shipment:
        return None
    
    # Get status history
    status_history = (
        db.query(ShipmentStatusHistory)
        .filter(ShipmentStatusHistory.shipment_id == shipment.id)
        .order_by(ShipmentStatusHistory.created_at.desc())
        .all()
    )
    
    # Convert to response format
    history_responses = [
        ShipmentStatusHistoryResponse(
            id=entry.id,
            shipment_id=entry.shipment_id,
            status=entry.status,
            location_id=entry.location_id,
            notes=entry.notes,
            created_at=entry.created_at
        )
        for entry in status_history
    ]
    
    return TrackingResponse(
        tracking_number=shipment.tracking_number,
        current_status=shipment.status.value,
        status_history=history_responses,
        estimated_delivery=shipment.estimated_delivery
    )

def update_shipment_tracking(
    db: Session,
    tracking_number: str,
    status: str,
    location_id: Optional[int] = None,
    notes: Optional[str] = None
) -> bool:
    """Update shipment tracking status"""
    shipment = crud_shipment.get_by_tracking_number(db, tracking_number=tracking_number)
    if not shipment:
        return False
    
    # Update shipment status
    shipment.status = status
    
    # Create status history entry
    create_status_history(
        db,
        shipment_id=shipment.id,
        status=status,
        location_id=location_id,
        notes=notes
    )
    
    db.commit()
    return True