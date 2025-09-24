from sqlalchemy import Column, Integer, String, Enum, Boolean
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class UserRole(enum.Enum):
    CUSTOMER = "customer"
    ADMIN = "admin"

class User(BaseModel):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.CUSTOMER)
    is_active = Column(Boolean, default=True)
    phone_number = Column(String, nullable=True)
    
    # Relationships
    sent_shipments = relationship("Shipment", foreign_keys="Shipment.sender_id", back_populates="sender")
    received_shipments = relationship("Shipment", foreign_keys="Shipment.receiver_id", back_populates="receiver")
    payments = relationship("Payment", back_populates="user")
    tickets = relationship("Ticket", foreign_keys="Ticket.customer_id", back_populates="customer")
    assigned_tickets = relationship("Ticket", foreign_keys="Ticket.assigned_to_id", back_populates="assigned_to")