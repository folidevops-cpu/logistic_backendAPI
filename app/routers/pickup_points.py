from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin_user
from app.models.user import User
from app.schemas.pickup_point import (
    PickupPointCreate, 
    PickupPointUpdate, 
    PickupPointResponse, 
    PickupPointSearch
)
from app.crud.pickup_point import pickup_point as crud_pickup_point

router = APIRouter()

@router.get("/", response_model=List[PickupPointResponse])
def read_pickup_points(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all active pickup points"""
    pickup_points = crud_pickup_point.get_active(db, skip=skip, limit=limit)
    return pickup_points

@router.post("/search", response_model=List[PickupPointResponse])
def search_pickup_points(
    search_params: PickupPointSearch,
    db: Session = Depends(get_db)
):
    """Search pickup points by location"""
    pickup_points = crud_pickup_point.get_by_location(
        db,
        latitude=search_params.latitude,
        longitude=search_params.longitude,
        radius_km=search_params.radius_km
    )
    return pickup_points

@router.get("/{pickup_point_id}", response_model=PickupPointResponse)
def read_pickup_point(
    pickup_point_id: int,
    db: Session = Depends(get_db)
):
    """Get pickup point by ID"""
    pickup_point = crud_pickup_point.get(db, id=pickup_point_id)
    if not pickup_point:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pickup point not found"
        )
    return pickup_point

# Admin only endpoints
@router.post("/", response_model=PickupPointResponse)
def create_pickup_point(
    pickup_point_in: PickupPointCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Create new pickup point (admin only)"""
    pickup_point = crud_pickup_point.create(db, obj_in=pickup_point_in)
    return pickup_point

@router.put("/{pickup_point_id}", response_model=PickupPointResponse)
def update_pickup_point(
    pickup_point_id: int,
    pickup_point_in: PickupPointUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update pickup point (admin only)"""
    pickup_point = crud_pickup_point.get(db, id=pickup_point_id)
    if not pickup_point:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pickup point not found"
        )
    pickup_point = crud_pickup_point.update(db, db_obj=pickup_point, obj_in=pickup_point_in)
    return pickup_point

@router.delete("/{pickup_point_id}")
def delete_pickup_point(
    pickup_point_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Delete pickup point (admin only)"""
    pickup_point = crud_pickup_point.get(db, id=pickup_point_id)
    if not pickup_point:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pickup point not found"
        )
    crud_pickup_point.remove(db, id=pickup_point_id)
    return {"message": "Pickup point deleted successfully"}