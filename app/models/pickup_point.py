from sqlalchemy import Column, Integer, String, Float, Text, Boolean, Time
from sqlalchemy.orm import relationship
from app.models.base import BaseModel

class PickupPoint(BaseModel):
    __tablename__ = "pickup_points"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    address = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    capacity = Column(Integer, default=100)
    current_packages = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    opening_time = Column(Time, nullable=True)
    closing_time = Column(Time, nullable=True)
    description = Column(Text, nullable=True)
    contact_phone = Column(String, nullable=True)
    
    # Relationships
    pickup_shipments = relationship("Shipment", foreign_keys="Shipment.pickup_point_id", back_populates="pickup_point")
    dropoff_shipments = relationship("Shipment", foreign_keys="Shipment.dropoff_point_id", back_populates="dropoff_point")
    shipment_statuses = relationship("ShipmentStatusHistory", back_populates="location")