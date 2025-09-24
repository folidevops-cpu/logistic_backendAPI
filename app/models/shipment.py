from sqlalchemy import Column, Integer, String, Float, Enum, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from app.models.base import BaseModel
import enum

class ShipmentStatus(enum.Enum):
    CREATED = "created"
    PAID = "paid"
    AT_PICKUP = "at_pickup"
    IN_TRANSIT = "in_transit"
    AT_DROPOFF = "at_dropoff"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class Shipment(BaseModel):
    __tablename__ = "shipments"

    id = Column(Integer, primary_key=True, index=True)
    tracking_number = Column(String, unique=True, index=True, nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    receiver_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    pickup_point_id = Column(Integer, ForeignKey("pickup_points.id"), nullable=False)
    dropoff_point_id = Column(Integer, ForeignKey("pickup_points.id"), nullable=False)
    
    # Package details
    weight = Column(Float, nullable=False)  # in kg
    dimensions_length = Column(Float, nullable=True)  # in cm
    dimensions_width = Column(Float, nullable=True)
    dimensions_height = Column(Float, nullable=True)
    description = Column(Text, nullable=True)
    
    # Pricing and status
    price = Column(Float, nullable=False)
    status = Column(Enum(ShipmentStatus), default=ShipmentStatus.CREATED)
    
    # Receiver details (for when receiver doesn't have account)
    receiver_name = Column(String, nullable=True)
    receiver_email = Column(String, nullable=True)
    receiver_phone = Column(String, nullable=True)
    
    # Delivery details
    pickup_code = Column(String, nullable=True)  # Code for pickup
    delivery_code = Column(String, nullable=True)  # Code for delivery
    estimated_delivery = Column(DateTime, nullable=True)
    
    # Relationships
    sender = relationship("User", foreign_keys=[sender_id], back_populates="sent_shipments")
    receiver = relationship("User", foreign_keys=[receiver_id], back_populates="received_shipments")
    pickup_point = relationship("PickupPoint", foreign_keys=[pickup_point_id], back_populates="pickup_shipments")
    dropoff_point = relationship("PickupPoint", foreign_keys=[dropoff_point_id], back_populates="dropoff_shipments")
    status_history = relationship("ShipmentStatusHistory", back_populates="shipment")
    payments = relationship("Payment", back_populates="shipment")
    tickets = relationship("Ticket", back_populates="shipment")