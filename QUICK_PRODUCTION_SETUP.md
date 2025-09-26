# Quick Production Setup Guide

This guide covers the most critical items to make the API production-ready in the shortest time possible.

## 🚨 Critical Items (30 minutes setup)

### 1. Secure SECRET_KEY (5 minutes)

**Update `.env` file:**
```bash
# Generate a secure key
python -c "import secrets; print(secrets.token_hex(32))"

# Update .env
SECRET_KEY=your_generated_secure_key_here
```

### 2. Fix CORS Configuration (5 minutes)

**Update `app/config.py`:**
```python
# Replace this:
ALLOWED_HOSTS: list[str] = ["*"]

# With specific domains:
ALLOWED_HOSTS: list[str] = [
    "https://mylogistics.com",
    "https://admin.mylogistics.com",
    "https://api.mylogistics.com"
]
```

### 3. Add Global Exception Handler (10 minutes)

**Update `app/main.py`:**
```python
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import logging
import uuid
from datetime import datetime

# Add after app = FastAPI()
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    error_id = str(uuid.uuid4())
    
    # Log the error
    logging.error(
        f"Global exception [{error_id}]: {str(exc)}",
        extra={
            "error_id": error_id,
            "path": request.url.path,
            "method": request.method,
            "timestamp": datetime.utcnow().isoformat()
        },
        exc_info=True
    )
    
    # Don't expose internal errors to clients
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail, "error_id": error_id}
        )
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error", 
            "error_id": error_id,
            "timestamp": datetime.utcnow().isoformat()
        }
    )
```

### 4. Configure Structured Logging (10 minutes)

**Create `app/logging_config.py`:**
```python
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add extra fields if present
        if hasattr(record, 'error_id'):
            log_entry['error_id'] = record.error_id
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        if hasattr(record, 'path'):
            log_entry['path'] = record.path
            
        return json.dumps(log_entry)

def setup_logging():
    """Configure structured logging for the application"""
    formatter = JSONFormatter()
    
    # Configure root logger
    logging.basicConfig(
        level=logging.INFO,
        format='%(message)s',
        handlers=[
            logging.StreamHandler()
        ]
    )
    
    # Configure specific loggers
    for logger_name in ['app', 'uvicorn', 'sqlalchemy']:
        logger = logging.getLogger(logger_name)
        logger.handlers = []
        handler = logging.StreamHandler()
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
```

**Update `app/main.py`:**
```python
from app.logging_config import setup_logging

# Add at the beginning of the file
setup_logging()
```

## ⚠️ Important Items (2 hours setup)

### 1. Enhanced Health Checks (30 minutes)

**Create `app/routers/health.py`:**
```python
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.database import get_db
from app.config import settings
from datetime import datetime
import httpx
import asyncio

router = APIRouter()

@router.get("/health")
async def basic_health():
    """Basic health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": "1.0.0"
    }

@router.get("/health/detailed")
async def detailed_health(db: Session = Depends(get_db)):
    """Detailed health check with dependencies"""
    checks = {}
    overall_healthy = True
    
    # Database check
    try:
        result = db.execute(text("SELECT 1")).scalar()
        checks["database"] = {
            "status": "healthy" if result == 1 else "unhealthy",
            "response_time_ms": 0  # You can measure this
        }
    except Exception as e:
        checks["database"] = {"status": "unhealthy", "error": str(e)}
        overall_healthy = False
    
    # External services check
    async def check_external_service(name: str, url: str):
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                start_time = datetime.utcnow()
                response = await client.get(url)
                response_time = (datetime.utcnow() - start_time).total_seconds() * 1000
                
                return {
                    name: {
                        "status": "healthy" if response.status_code < 500 else "degraded",
                        "status_code": response.status_code,
                        "response_time_ms": round(response_time, 2)
                    }
                }
        except Exception as e:
            return {name: {"status": "unhealthy", "error": str(e)}}
    
    # Check external services
    external_checks = await asyncio.gather(
        check_external_service("stripe", "https://status.stripe.com/api/v2/status.json"),
        check_external_service("sendgrid", "https://status.sendgrid.com/api/v2/status.json"),
        return_exceptions=True
    )
    
    for check in external_checks:
        if isinstance(check, dict):
            checks.update(check)
    
    return {
        "status": "healthy" if overall_healthy else "unhealthy",
        "timestamp": datetime.utcnow(),
        "checks": checks
    }
```

**Add to `app/main.py`:**
```python
from app.routers import health
app.include_router(health.router, tags=["health"])
```

### 2. Environment Validation (30 minutes)

**Update `app/config.py`:**
```python
from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost/logistics_db"
    
    # JWT Settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Environment
    ENVIRONMENT: str = "development"  # development, staging, production
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"
    
    def validate_production_settings(self):
        """Validate settings for production environment"""
        if self.ENVIRONMENT == "production":
            errors = []
            
            if self.SECRET_KEY == "your-secret-key-change-in-production":
                errors.append("SECRET_KEY must be changed from default value")
            
            if len(self.SECRET_KEY) < 32:
                errors.append("SECRET_KEY must be at least 32 characters long")
            
            if "*" in self.ALLOWED_HOSTS:
                errors.append("ALLOWED_HOSTS cannot contain '*' in production")
            
            if self.DEBUG:
                errors.append("DEBUG must be False in production")
            
            if not self.DATABASE_URL.startswith("postgresql"):
                errors.append("DATABASE_URL must use PostgreSQL in production")
            
            if errors:
                raise ValueError(f"Production validation failed: {'; '.join(errors)}")

settings = Settings()

# Validate on import
if settings.ENVIRONMENT == "production":
    settings.validate_production_settings()
```

### 3. Basic Rate Limiting (30 minutes)

**Install dependencies:**
```bash
pip install slowapi redis
```

**Create `app/middleware/rate_limit.py`:**
```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request, HTTPException
import redis.asyncio as redis
from app.config import settings

# Configure limiter
limiter = Limiter(key_func=get_remote_address)

async def rate_limit_exceeded_handler(request: Request, exc: RateLimitExceeded):
    """Custom rate limit exceeded handler"""
    return HTTPException(
        status_code=429,
        detail={
            "error": "Rate limit exceeded",
            "message": f"Rate limit exceeded: {exc.detail}",
            "retry_after": getattr(exc, 'retry_after', None)
        }
    )
```

**Update `app/main.py`:**
```python
from app.middleware.rate_limit import limiter, rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

# Add to app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

# Example usage in routes (add to existing routes)
from slowapi import Limiter

@app.get("/api/v1/shipments/")
@limiter.limit("100/minute")  # Allow 100 requests per minute per IP
async def get_shipments(request: Request, ...):
    # existing code
```

### 4. Database Connection Optimization (30 minutes)

**Update `app/database.py`:**
```python
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool
from app.config import settings

# Optimized engine configuration
engine = create_engine(
    settings.DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,          # Number of connections to maintain
    max_overflow=30,       # Additional connections allowed
    pool_pre_ping=True,    # Validate connections before use
    pool_recycle=3600,     # Recycle connections every hour
    echo=settings.DEBUG    # Log SQL queries in debug mode
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## 🔄 Environment Files

### Production .env Template
```bash
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/logistics_db

# JWT
SECRET_KEY=your_64_character_secret_key_generated_with_secrets_module
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Environment
ENVIRONMENT=production
DEBUG=false

# CORS
ALLOWED_HOSTS=["https://yourdomain.com","https://api.yourdomain.com"]

# External Services
STRIPE_SECRET_KEY=sk_live_your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=pk_live_your_stripe_publishable_key
SENDGRID_API_KEY=SG.your_sendgrid_api_key
TWILIO_ACCOUNT_SID=ACyour_twilio_account_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token

# Redis (for caching and rate limiting)
REDIS_URL=redis://localhost:6379/0

# Monitoring
SENTRY_DSN=https://your_sentry_dsn@sentry.io/project_id
```

## 🚀 Quick Deployment Commands

### Using Docker
```bash
# Build production image
docker build -f Dockerfile.prod -t logistics-api:latest .

# Run with environment file
docker run -d \
  --name logistics-api \
  -p 8000:8000 \
  --env-file .env.prod \
  logistics-api:latest
```

### Using systemd service
```bash
# Create service file
sudo tee /etc/systemd/system/logistics-api.service > /dev/null <<EOF
[Unit]
Description=Logistics API
After=network.target

[Service]
Type=exec
User=www-data
Group=www-data
WorkingDirectory=/opt/logistics-api
Environment=PATH=/opt/logistics-api/venv/bin
EnvironmentFile=/opt/logistics-api/.env
ExecStart=/opt/logistics-api/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Start service
sudo systemctl enable logistics-api
sudo systemctl start logistics-api
```

This quick setup addresses the most critical production readiness issues and provides a solid foundation for a production deployment.