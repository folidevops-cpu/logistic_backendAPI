from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin_user
from app.models.user import User
from app.models.shipment import ShipmentStatus
from app.schemas.shipment import (
    ShipmentCreate, 
    ShipmentUpdate, 
    ShipmentResponse, 
    PriceCalculation,
    PriceResponse
)
from app.crud.shipment import shipment as crud_shipment
from app.services.pricing_service import calculate_shipment_price

router = APIRouter()

@router.post("/calculate-price", response_model=PriceResponse)
def calculate_price(
    price_calc: PriceCalculation,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Calculate price for a shipment"""
    price_info = calculate_shipment_price(
        db,
        pickup_point_id=price_calc.pickup_point_id,
        dropoff_point_id=price_calc.dropoff_point_id,
        weight=price_calc.weight
    )
    return price_info

@router.post("/", response_model=ShipmentResponse)
def create_shipment(
    shipment_in: ShipmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new shipment"""
    # Calculate price
    price_info = calculate_shipment_price(
        db,
        pickup_point_id=shipment_in.pickup_point_id,
        dropoff_point_id=shipment_in.dropoff_point_id,
        weight=shipment_in.weight
    )
    
    # Create shipment
    shipment = crud_shipment.create(
        db, 
        obj_in=shipment_in, 
        sender_id=current_user.id,
        price=price_info.price
    )
    return shipment

@router.get("/my", response_model=List[ShipmentResponse])
def read_my_shipments(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's shipments"""
    shipments = crud_shipment.get_by_sender(
        db, sender_id=current_user.id, skip=skip, limit=limit
    )
    return shipments

@router.get("/{shipment_id}", response_model=ShipmentResponse)
def read_shipment(
    shipment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get shipment by ID"""
    shipment = crud_shipment.get(db, id=shipment_id)
    if not shipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found"
        )
    
    # Check if user has access to this shipment
    if shipment.sender_id != current_user.id and shipment.receiver_id != current_user.id:
        # Allow admins to view any shipment
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    
    return shipment

# Admin only endpoints
@router.get("/", response_model=List[ShipmentResponse])
def read_shipments(
    skip: int = 0,
    limit: int = 100,
    status_filter: ShipmentStatus = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get all shipments (admin only)"""
    if status_filter:
        shipments = crud_shipment.get_by_status(
            db, status=status_filter, skip=skip, limit=limit
        )
    else:
        shipments = crud_shipment.get_multi(db, skip=skip, limit=limit)
    return shipments

@router.put("/{shipment_id}", response_model=ShipmentResponse)
def update_shipment(
    shipment_id: int,
    shipment_in: ShipmentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update shipment (admin only)"""
    shipment = crud_shipment.get(db, id=shipment_id)
    if not shipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found"
        )
    
    shipment = crud_shipment.update(db, db_obj=shipment, obj_in=shipment_in)
    return shipment

@router.put("/{shipment_id}/status")
def update_shipment_status(
    shipment_id: int,
    status: ShipmentStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update shipment status (admin only)"""
    shipment = crud_shipment.update_status(db, shipment_id=shipment_id, status=status)
    if not shipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found"
        )
    return {"message": "Shipment status updated successfully"}