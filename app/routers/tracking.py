from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin_user
from app.models.user import User
from app.schemas.tracking import TrackingResponse, TrackingUpdate
from app.crud.shipment import shipment as crud_shipment
from app.services.tracking_service import get_shipment_tracking, update_shipment_tracking

router = APIRouter()

@router.get("/{tracking_number}", response_model=TrackingResponse)
def track_shipment(
    tracking_number: str,
    db: Session = Depends(get_db)
):
    """Track shipment by tracking number (public endpoint)"""
    tracking_info = get_shipment_tracking(db, tracking_number=tracking_number)
    if not tracking_info:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tracking number not found"
        )
    return tracking_info

@router.post("/{tracking_number}/update")
def update_tracking(
    tracking_number: str,
    tracking_update: TrackingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update shipment tracking status (admin only)"""
    success = update_shipment_tracking(
        db, 
        tracking_number=tracking_number,
        status=tracking_update.status,
        location_id=tracking_update.location_id,
        notes=tracking_update.notes
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found"
        )
    
    return {"message": "Tracking updated successfully"}