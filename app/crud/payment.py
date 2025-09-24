from typing import List, Optional
from sqlalchemy.orm import Session
from app.crud.base import CRUDBase
from app.models.payment import Payment, PaymentStatus
from app.schemas.payment import PaymentCreate, PaymentUpdate

class CRUDPayment(CRUDBase[Payment, PaymentCreate, PaymentUpdate]):
    def create(self, db: Session, *, obj_in: PaymentCreate, user_id: int) -> Payment:
        db_obj = Payment(
            shipment_id=obj_in.shipment_id,
            user_id=user_id,
            amount=obj_in.amount,
            currency=obj_in.currency,
            provider=obj_in.provider,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    def get_by_shipment(self, db: Session, *, shipment_id: int) -> Optional[Payment]:
        return db.query(Payment).filter(Payment.shipment_id == shipment_id).first()
    
    def get_by_user(self, db: Session, *, user_id: int, skip: int = 0, limit: int = 100) -> List[Payment]:
        return (
            db.query(Payment)
            .filter(Payment.user_id == user_id)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def get_by_status(self, db: Session, *, status: PaymentStatus, skip: int = 0, limit: int = 100) -> List[Payment]:
        return (
            db.query(Payment)
            .filter(Payment.status == status)
            .offset(skip)
            .limit(limit)
            .all()
        )
    
    def update_status(
        self, 
        db: Session, 
        *, 
        payment_id: int, 
        status: PaymentStatus, 
        provider_payment_id: Optional[str] = None
    ) -> Optional[Payment]:
        payment = self.get(db, id=payment_id)
        if payment:
            payment.status = status
            if provider_payment_id:
                payment.provider_payment_id = provider_payment_id
            db.commit()
            db.refresh(payment)
        return payment

payment = CRUDPayment(Payment)