from sqlalchemy.orm import Session
from app.schemas.shipment import PriceResponse
from app.crud.pickup_point import pickup_point as crud_pickup_point
import math

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two points using Haversine formula"""
    # Convert latitude and longitude from degrees to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    # Radius of Earth in kilometers
    r = 6371
    return c * r

def calculate_shipment_price(
    db: Session,
    pickup_point_id: int,
    dropoff_point_id: int,
    weight: float
) -> PriceResponse:
    """Calculate shipment price based on distance and weight"""
    
    # Get pickup and dropoff points
    pickup_point = crud_pickup_point.get(db, id=pickup_point_id)
    dropoff_point = crud_pickup_point.get(db, id=dropoff_point_id)
    
    if not pickup_point or not dropoff_point:
        raise ValueError("Invalid pickup or dropoff point")
    
    # Calculate distance
    distance_km = calculate_distance(
        pickup_point.latitude, pickup_point.longitude,
        dropoff_point.latitude, dropoff_point.longitude
    )
    
    # Pricing calculation
    base_price = 5.00  # Base price in USD
    distance_rate = 0.50  # per km
    weight_rate = 2.00  # per kg (for weight > 1kg)
    
    # Calculate price components
    distance_cost = distance_km * distance_rate
    weight_factor = max(0, weight - 1) * weight_rate  # Free for first 1kg
    
    total_price = base_price + distance_cost + weight_factor
    
    return PriceResponse(
        price=round(total_price, 2),
        distance_km=round(distance_km, 2),
        weight_factor=round(weight_factor, 2),
        base_price=base_price
    )