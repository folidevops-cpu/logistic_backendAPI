from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any

from app.database import get_db
from app.dependencies import get_current_admin_user
from app.models.user import User
from app.services.reports_service import (
    get_shipment_stats,
    get_revenue_stats,
    get_popular_routes,
    get_pickup_point_usage,
    get_ticket_stats
)

router = APIRouter()

@router.get("/shipments")
def get_shipment_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
) -> Dict[str, Any]:
    """Get shipment statistics (admin only)"""
    return get_shipment_stats(db)

@router.get("/revenue")
def get_revenue_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
) -> Dict[str, Any]:
    """Get revenue statistics (admin only)"""
    return get_revenue_stats(db)

@router.get("/routes")
def get_popular_routes_report(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
) -> Dict[str, Any]:
    """Get popular routes report (admin only)"""
    return get_popular_routes(db, limit=limit)

@router.get("/pickup-points")
def get_pickup_point_usage_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
) -> Dict[str, Any]:
    """Get pickup point usage statistics (admin only)"""
    return get_pickup_point_usage(db)

@router.get("/tickets")
def get_ticket_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
) -> Dict[str, Any]:
    """Get ticket statistics (admin only)"""
    return get_ticket_stats(db)

@router.get("/dashboard")
def get_dashboard_data(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
) -> Dict[str, Any]:
    """Get combined dashboard data (admin only)"""
    return {
        "shipments": get_shipment_stats(db),
        "revenue": get_revenue_stats(db),
        "popular_routes": get_popular_routes(db, limit=5),
        "pickup_points": get_pickup_point_usage(db),
        "tickets": get_ticket_stats(db)
    }