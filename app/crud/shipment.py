from typing import List, Optional
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.models.shipment import Shipment, ShipmentStatus
from app.schemas.shipment import ShipmentCreate, ShipmentUpdate
from app.auth.utils import generate_tracking_number, generate_pickup_code, generate_delivery_code

class CRUDShipment(CRUDBase[Shipment, ShipmentCreate, ShipmentUpdate]):
    def create(self, db: Session, *, obj_in: ShipmentCreate, sender_id: int, price: float) -> Shipment:
        tracking_number = generate_tracking_number()
        pickup_code = generate_pickup_code()
        delivery_code = generate_delivery_code()
        
        db_obj = Shipment(
            tracking_number=tracking_number,
            sender_id=sender_id,
            pickup_point_id=obj_in.pickup_point_id,
            dropoff_point_id=obj_in.dropoff_point_id,
            weight=obj_in.weight,
            dimensions_length=obj_in.dimensions_length,
            dimensions_width=obj_in.dimensions_width,
            dimensions_height=obj_in.dimensions_height,
            description=obj_in.description,
            receiver_name=obj_in.receiver_name,
            receiver_email=obj_in.receiver_email,
            receiver_phone=obj_in.receiver_phone,
            price=price,
            pickup_code=pickup_code,
            delivery_code=delivery_code,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def get_by_tracking_number(self, db: Session, *, tracking_number: str) -> Optional[Shipment]:
        return db.query(Shipment).filter(Shipment.tracking_number == tracking_number).first()
    
    def get_by_sender(self, db: Session, *, sender_id: int, skip: int = 0, limit: int = 100) -> List[Shipment]:
        return (
            db.query(Shipment)
            .filter(Shipment.sender_id == sender_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_receiver(self, db: Session, *, receiver_id: int, skip: int = 0, limit: int = 100) -> List[Shipment]:
        return (
            db.query(Shipment)
            .filter(Shipment.receiver_id == receiver_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_status(self, db: Session, *, status: ShipmentStatus, skip: int = 0, limit: int = 100) -> List[Shipment]:
        return (
            db.query(Shipment)
            .filter(Shipment.status == status)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_pickup_point(self, db: Session, *, pickup_point_id: int, skip: int = 0, limit: int = 100) -> List[Shipment]:
        return (
            db.query(Shipment)
            .filter(Shipment.pickup_point_id == pickup_point_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def update_status(self, db: Session, *, shipment_id: int, status: ShipmentStatus) -> Optional[Shipment]:
        shipment = self.get(db, id=shipment_id)
        if shipment:
            shipment.status = status
            db.commit()
            db.refresh(shipment)
        return shipment

shipment = CRUDShipment(Shipment)