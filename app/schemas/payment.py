from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.models.payment import PaymentStatus, PaymentProvider

class PaymentBase(BaseModel):
    amount: float
    currency: str = "USD"
    provider: PaymentProvider

class PaymentCreate(PaymentBase):
    shipment_id: int

class PaymentUpdate(BaseModel):
    status: PaymentStatus
    provider_payment_id: Optional[str] = None

class PaymentResponse(PaymentBase):
    id: int
    shipment_id: int
    user_id: int
    status: PaymentStatus
    provider_payment_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class PaymentIntent(BaseModel):
    shipment_id: int
    payment_method: str = "stripe"

class PaymentIntentResponse(BaseModel):
    client_secret: str
    payment_intent_id: str