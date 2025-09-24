from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.crud.base import CRUDBase
from app.models.pickup_point import PickupPoint
from app.schemas.pickup_point import PickupPointCreate, PickupPointUpdate

class CRUDPickupPoint(CRUDBase[PickupPoint, PickupPointCreate, PickupPointUpdate]):
    def get_active(self, db: Session, skip: int = 0, limit: int = 100) -> List[PickupPoint]:
        return (
            db.query(PickupPoint)
            .filter(PickupPoint.is_active == True)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_location(
        self, 
        db: Session, 
        *, 
        latitude: float, 
        longitude: float, 
        radius_km: float = 10.0
    ) -> List[PickupPoint]:
        """Find pickup points within a radius of given coordinates"""
        # Using the Haversine formula for distance calculation
        distance_subquery = (
            6371 * func.acos(
                func.cos(func.radians(latitude)) *
                func.cos(func.radians(PickupPoint.latitude)) *
                func.cos(func.radians(PickupPoint.longitude) - func.radians(longitude)) +
                func.sin(func.radians(latitude)) *
                func.sin(func.radians(PickupPoint.latitude))
            )
        ).label('distance')
        
        return (
            db.query(PickupPoint)
            .filter(PickupPoint.is_active == True)
            .having(distance_subquery <= radius_km)
            .order_by(distance_subquery)
            .all()
        )
    
    def increment_packages(self, db: Session, pickup_point_id: int) -> Optional[PickupPoint]:
        pickup_point = self.get(db, id=pickup_point_id)
        if pickup_point:
            pickup_point.current_packages += 1
            db.commit()
            db.refresh(pickup_point)
        return pickup_point
    
    def decrement_packages(self, db: Session, pickup_point_id: int) -> Optional[PickupPoint]:
        pickup_point = self.get(db, id=pickup_point_id)
        if pickup_point and pickup_point.current_packages > 0:
            pickup_point.current_packages -= 1
            db.commit()
            db.refresh(pickup_point)
        return pickup_point

pickup_point = CRUDPickupPoint(PickupPoint)