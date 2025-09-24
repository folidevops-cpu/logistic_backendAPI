import secrets
import string

def generate_tracking_number(length: int = 12) -> str:
    """Generate a unique tracking number"""
    characters = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))

def generate_pickup_code(length: int = 6) -> str:
    """Generate a pickup code for package collection"""
    digits = string.digits
    return ''.join(secrets.choice(digits) for _ in range(length))

def generate_delivery_code(length: int = 6) -> str:
    """Generate a delivery code for package drop-off"""
    digits = string.digits
    return ''.join(secrets.choice(digits) for _ in range(length))

def generate_secure_token(length: int = 32) -> str:
    """Generate a secure random token"""
    return secrets.token_urlsafe(length)