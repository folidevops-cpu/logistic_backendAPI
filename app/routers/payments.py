from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin_user
from app.models.user import User
from app.schemas.payment import (
    PaymentCreate, 
    PaymentResponse, 
    PaymentIntent,
    PaymentIntentResponse
)
from app.crud.payment import payment as crud_payment
from app.services.payment_service import create_payment_intent, process_payment

router = APIRouter()

@router.post("/intent", response_model=PaymentIntentResponse)
def create_intent(
    payment_intent: PaymentIntent,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create payment intent for shipment"""
    intent_response = create_payment_intent(
        db,
        shipment_id=payment_intent.shipment_id,
        user_id=current_user.id,
        payment_method=payment_intent.payment_method
    )
    
    if not intent_response:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unable to create payment intent"
        )
    
    return intent_response

@router.post("/", response_model=PaymentResponse)
def create_payment(
    payment_in: PaymentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a payment"""
    payment = crud_payment.create(db, obj_in=payment_in, user_id=current_user.id)
    return payment

@router.get("/my", response_model=List[PaymentResponse])
def read_my_payments(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's payments"""
    payments = crud_payment.get_by_user(
        db, user_id=current_user.id, skip=skip, limit=limit
    )
    return payments

@router.get("/{payment_id}", response_model=PaymentResponse)
def read_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get payment by ID"""
    payment = crud_payment.get(db, id=payment_id)
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )
    
    # Check if user has access to this payment
    if payment.user_id != current_user.id:
        # Allow admins to view any payment
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    
    return payment

@router.post("/{payment_id}/process")
def process_payment_endpoint(
    payment_id: int,
    provider_payment_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Process payment confirmation"""
    success = process_payment(
        db,
        payment_id=payment_id,
        provider_payment_id=provider_payment_id
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment processing failed"
        )
    
    return {"message": "Payment processed successfully"}

# Admin only endpoints
@router.get("/", response_model=List[PaymentResponse])
def read_payments(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get all payments (admin only)"""
    payments = crud_payment.get_multi(db, skip=skip, limit=limit)
    return payments