from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost/logistics_db"
    
    # JWT Settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_HOSTS: list[str] = ["*"]
    
    # External Services
    STRIPE_SECRET_KEY: Optional[str] = None
    STRIPE_PUBLISHABLE_KEY: Optional[str] = None
    SENDGRID_API_KEY: Optional[str] = None
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    REDIS_URL: str = "redis://localhost:6379"
    
    # App Settings
    PROJECT_NAME: str = "Logistics Platform API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "A comprehensive logistics platform with pickup points"
    
    class Config:
        env_file = ".env"

settings = Settings()