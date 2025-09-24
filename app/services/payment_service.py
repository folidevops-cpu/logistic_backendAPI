from typing import Optional
from sqlalchemy.orm import Session
from app.models.payment import PaymentStatus, PaymentProvider
from app.models.shipment import ShipmentStatus
from app.schemas.payment import PaymentIntentResponse
from app.crud.payment import payment as crud_payment
from app.crud.shipment import shipment as crud_shipment
from app.config import settings

def create_payment_intent(
    db: Session,
    shipment_id: int,
    user_id: int,
    payment_method: str = "stripe"
) -> Optional[PaymentIntentResponse]:
    """Create a payment intent for Stripe or other payment providers"""
    
    # Get shipment to get the amount
    shipment = crud_shipment.get(db, id=shipment_id)
    if not shipment:
        return None
    
    # Check if payment already exists
    existing_payment = crud_payment.get_by_shipment(db, shipment_id=shipment_id)
    if existing_payment and existing_payment.status == PaymentStatus.COMPLETED:
        return None  # Already paid
    
    if payment_method.lower() == "stripe":
        return create_stripe_payment_intent(db, shipment, user_id)
    else:
        # Add other payment providers here
        return None

def create_stripe_payment_intent(
    db: Session,
    shipment,
    user_id: int
) -> Optional[PaymentIntentResponse]:
    """Create Stripe payment intent"""
    try:
        import stripe
        stripe.api_key = settings.STRIPE_SECRET_KEY
        
        # Create payment intent
        intent = stripe.PaymentIntent.create(
            amount=int(shipment.price * 100),  # Convert to cents
            currency='usd',
            metadata={
                'shipment_id': shipment.id,
                'user_id': user_id
            }
        )
        
        # Create payment record
        from app.schemas.payment import PaymentCreate
        payment_data = PaymentCreate(
            shipment_id=shipment.id,
            amount=shipment.price,
            currency="USD",
            provider=PaymentProvider.STRIPE
        )
        
        payment = crud_payment.create(db, obj_in=payment_data, user_id=user_id)
        
        # Update payment with Stripe payment intent ID
        crud_payment.update_status(
            db,
            payment_id=payment.id,
            status=PaymentStatus.PENDING,
            provider_payment_id=intent.id
        )
        
        return PaymentIntentResponse(
            client_secret=intent.client_secret,
            payment_intent_id=intent.id
        )
        
    except Exception as e:
        print(f"Error creating Stripe payment intent: {e}")
        return None

def process_payment(
    db: Session,
    payment_id: int,
    provider_payment_id: str
) -> bool:
    """Process payment confirmation"""
    
    # Get payment
    payment = crud_payment.get(db, id=payment_id)
    if not payment:
        return False
    
    # Update payment status
    crud_payment.update_status(
        db,
        payment_id=payment_id,
        status=PaymentStatus.COMPLETED,
        provider_payment_id=provider_payment_id
    )
    
    # Update shipment status to paid
    crud_shipment.update_status(
        db,
        shipment_id=payment.shipment_id,
        status=ShipmentStatus.PAID
    )
    
    return True

def refund_payment(
    db: Session,
    payment_id: int
) -> bool:
    """Process payment refund"""
    
    payment = crud_payment.get(db, id=payment_id)
    if not payment or payment.status != PaymentStatus.COMPLETED:
        return False
    
    try:
        if payment.provider == PaymentProvider.STRIPE:
            import stripe
            stripe.api_key = settings.STRIPE_SECRET_KEY
            
            # Create refund
            stripe.Refund.create(
                payment_intent=payment.provider_payment_id
            )
        
        # Update payment status
        crud_payment.update_status(
            db,
            payment_id=payment_id,
            status=PaymentStatus.REFUNDED
        )
        
        return True
        
    except Exception as e:
        print(f"Error processing refund: {e}")
        return False