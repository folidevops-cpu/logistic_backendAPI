from typing import Optional
from twilio.rest import Client
from app.config import settings

def send_sms(to_number: str, message: str) -> bool:
    """Send SMS using Twilio"""
    
    if not settings.TWILIO_ACCOUNT_SID or not settings.TWILIO_AUTH_TOKEN:
        print("Twilio credentials not configured")
        return False
    
    try:
        client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
        
        message = client.messages.create(
            body=message,
            from_='+1234567890',  # Replace with your Twilio phone number
            to=to_number
        )
        
        return message.sid is not None
        
    except Exception as e:
        print(f"Error sending SMS: {e}")
        return False

def send_shipment_created_sms(
    to_number: str,
    tracking_number: str,
    pickup_point_name: str
) -> bool:
    """Send shipment created SMS notification"""
    
    message = f"""
Shipment created! 
Tracking: {tracking_number}
Pickup: {pickup_point_name}
Track: https://logistics-platform.com/track/{tracking_number}
    """.strip()
    
    return send_sms(to_number, message)

def send_shipment_status_sms(
    to_number: str,
    tracking_number: str,
    status: str,
    location_name: Optional[str] = None
) -> bool:
    """Send shipment status update SMS"""
    
    location_text = f" at {location_name}" if location_name else ""
    status_readable = status.replace('_', ' ').title()
    
    message = f"""
Shipment Update
Tracking: {tracking_number}
Status: {status_readable}{location_text}
Track: https://logistics-platform.com/track/{tracking_number}
    """.strip()
    
    return send_sms(to_number, message)

def send_pickup_ready_sms(
    to_number: str,
    tracking_number: str,
    pickup_code: str,
    pickup_point_name: str
) -> bool:
    """Send pickup ready SMS notification"""
    
    message = f"""
Package ready for pickup!
Tracking: {tracking_number}
Pickup Code: {pickup_code}
Location: {pickup_point_name}
    """.strip()
    
    return send_sms(to_number, message)

def send_delivery_ready_sms(
    to_number: str,
    tracking_number: str,
    delivery_code: str,
    dropoff_point_name: str
) -> bool:
    """Send delivery ready SMS notification"""
    
    message = f"""
Package delivered and ready for collection!
Tracking: {tracking_number}
Collection Code: {delivery_code}
Location: {dropoff_point_name}
    """.strip()
    
    return send_sms(to_number, message)