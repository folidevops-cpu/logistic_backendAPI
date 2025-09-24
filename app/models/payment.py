from sqlalchemy import Column, Integer, String, Float, Enum, ForeignKey, DateTime, func
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class PaymentStatus(enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

class PaymentProvider(enum.Enum):
    STRIPE = "stripe"
    PAYPAL = "paypal"

class Payment(BaseModel):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    shipment_id = Column(Integer, ForeignKey("shipments.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    provider = Column(Enum(PaymentProvider), nullable=False)
    provider_payment_id = Column(String, nullable=True)  # Stripe payment intent ID, etc.
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    
    # Relationships
    shipment = relationship("Shipment", back_populates="payments")
    user = relationship("User", back_populates="payments")