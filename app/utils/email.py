from typing import Optional
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from app.config import settings

def send_email(
    to_email: str,
    subject: str,
    html_content: str,
    from_email: str = "noreply@logistics-platform.com"
) -> bool:
    """Send email using SendGrid"""
    
    if not settings.SENDGRID_API_KEY:
        print("SendGrid API key not configured")
        return False
    
    try:
        message = Mail(
            from_email=from_email,
            to_emails=to_email,
            subject=subject,
            html_content=html_content
        )
        
        sg = SendGridAPIClient(api_key=settings.SENDGRID_API_KEY)
        response = sg.send(message)
        
        return response.status_code in [200, 201, 202]
        
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_shipment_created_email(
    to_email: str,
    tracking_number: str,
    pickup_point_name: str,
    dropoff_point_name: str
) -> bool:
    """Send shipment created confirmation email"""
    
    subject = f"Shipment Created - Tracking #{tracking_number}"
    html_content = f"""
    <html>
    <body>
        <h2>Your shipment has been created successfully!</h2>
        <p><strong>Tracking Number:</strong> {tracking_number}</p>
        <p><strong>Pickup Point:</strong> {pickup_point_name}</p>
        <p><strong>Drop-off Point:</strong> {dropoff_point_name}</p>
        <p>You can track your shipment at: <a href="https://logistics-platform.com/track/{tracking_number}">Track Package</a></p>
        <p>Thank you for using our logistics platform!</p>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_content)

def send_shipment_status_update_email(
    to_email: str,
    tracking_number: str,
    status: str,
    location_name: Optional[str] = None
) -> bool:
    """Send shipment status update email"""
    
    subject = f"Shipment Update - {tracking_number}"
    
    location_text = f" at {location_name}" if location_name else ""
    
    html_content = f"""
    <html>
    <body>
        <h2>Shipment Status Update</h2>
        <p><strong>Tracking Number:</strong> {tracking_number}</p>
        <p><strong>Status:</strong> {status.replace('_', ' ').title()}{location_text}</p>
        <p>Track your shipment: <a href="https://logistics-platform.com/track/{tracking_number}">Track Package</a></p>
        <p>Thank you for using our logistics platform!</p>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_content)

def send_payment_confirmation_email(
    to_email: str,
    tracking_number: str,
    amount: float,
    currency: str = "USD"
) -> bool:
    """Send payment confirmation email"""
    
    subject = f"Payment Confirmed - {tracking_number}"
    html_content = f"""
    <html>
    <body>
        <h2>Payment Confirmed</h2>
        <p>Your payment has been successfully processed.</p>
        <p><strong>Tracking Number:</strong> {tracking_number}</p>
        <p><strong>Amount:</strong> {currency} {amount:.2f}</p>
        <p>Your shipment will be processed shortly.</p>
        <p>Track your shipment: <a href="https://logistics-platform.com/track/{tracking_number}">Track Package</a></p>
        <p>Thank you for using our logistics platform!</p>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_content)