from typing import Dict, Any, List
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.models.shipment import Shipment, ShipmentStatus
from app.models.payment import Payment, PaymentStatus
from app.models.pickup_point import PickupPoint
from app.models.ticket import Ticket, TicketStatus, TicketPriority

def get_shipment_stats(db: Session) -> Dict[str, Any]:
    """Get shipment statistics"""
    
    # Total shipments
    total_shipments = db.query(Shipment).count()
    
    # Shipments by status
    status_counts = (
        db.query(Shipment.status, func.count(Shipment.id))
        .group_by(Shipment.status)
        .all()
    )
    
    status_breakdown = {status.value: count for status, count in status_counts}
    
    # Recent shipments (last 30 days)
    from datetime import datetime, timedelta
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    recent_shipments = (
        db.query(Shipment)
        .filter(Shipment.created_at >= thirty_days_ago)
        .count()
    )
    
    return {
        "total_shipments": total_shipments,
        "status_breakdown": status_breakdown,
        "recent_shipments": recent_shipments,
        "active_shipments": status_breakdown.get("in_transit", 0) + 
                           status_breakdown.get("at_pickup", 0) + 
                           status_breakdown.get("at_dropoff", 0)
    }

def get_revenue_stats(db: Session) -> Dict[str, Any]:
    """Get revenue statistics"""
    
    # Total revenue from completed payments
    total_revenue = (
        db.query(func.sum(Payment.amount))
        .filter(Payment.status == PaymentStatus.COMPLETED)
        .scalar() or 0
    )
    
    # Revenue by month (last 12 months)
    from datetime import datetime, timedelta
    twelve_months_ago = datetime.utcnow() - timedelta(days=365)
    
    monthly_revenue = (
        db.query(
            func.date_trunc('month', Payment.created_at).label('month'),
            func.sum(Payment.amount).label('revenue')
        )
        .filter(Payment.status == PaymentStatus.COMPLETED)
        .filter(Payment.created_at >= twelve_months_ago)
        .group_by(func.date_trunc('month', Payment.created_at))
        .order_by(func.date_trunc('month', Payment.created_at))
        .all()
    )
    
    # Average shipment value
    avg_shipment_value = (
        db.query(func.avg(Payment.amount))
        .filter(Payment.status == PaymentStatus.COMPLETED)
        .scalar() or 0
    )
    
    # Pending payments
    pending_revenue = (
        db.query(func.sum(Payment.amount))
        .filter(Payment.status == PaymentStatus.PENDING)
        .scalar() or 0
    )
    
    return {
        "total_revenue": float(total_revenue),
        "monthly_revenue": [
            {
                "month": month.strftime("%Y-%m"),
                "revenue": float(revenue)
            }
            for month, revenue in monthly_revenue
        ],
        "average_shipment_value": float(avg_shipment_value),
        "pending_revenue": float(pending_revenue)
    }

def get_popular_routes(db: Session, limit: int = 10) -> Dict[str, Any]:
    """Get most popular shipping routes"""
    
    popular_routes = (
        db.query(
            Shipment.pickup_point_id,
            Shipment.dropoff_point_id,
            func.count(Shipment.id).label('shipment_count')
        )
        .group_by(Shipment.pickup_point_id, Shipment.dropoff_point_id)
        .order_by(desc('shipment_count'))
        .limit(limit)
        .all()
    )
    
    # Get pickup point names
    routes_with_names = []
    for pickup_id, dropoff_id, count in popular_routes:
        pickup_point = db.query(PickupPoint).filter(PickupPoint.id == pickup_id).first()
        dropoff_point = db.query(PickupPoint).filter(PickupPoint.id == dropoff_id).first()
        
        routes_with_names.append({
            "pickup_point": pickup_point.name if pickup_point else "Unknown",
            "dropoff_point": dropoff_point.name if dropoff_point else "Unknown",
            "pickup_point_id": pickup_id,
            "dropoff_point_id": dropoff_id,
            "shipment_count": count
        })
    
    return {
        "popular_routes": routes_with_names
    }

def get_pickup_point_usage(db: Session) -> Dict[str, Any]:
    """Get pickup point usage statistics"""
    
    # Most used pickup points
    pickup_usage = (
        db.query(
            Shipment.pickup_point_id,
            func.count(Shipment.id).label('pickup_count')
        )
        .group_by(Shipment.pickup_point_id)
        .order_by(desc('pickup_count'))
        .limit(10)
        .all()
    )
    
    # Most used dropoff points
    dropoff_usage = (
        db.query(
            Shipment.dropoff_point_id,
            func.count(Shipment.id).label('dropoff_count')
        )
        .group_by(Shipment.dropoff_point_id)
        .order_by(desc('dropoff_count'))
        .limit(10)
        .all()
    )
    
    # Get pickup point details
    pickup_stats = []
    for point_id, count in pickup_usage:
        point = db.query(PickupPoint).filter(PickupPoint.id == point_id).first()
        if point:
            pickup_stats.append({
                "id": point.id,
                "name": point.name,
                "pickup_count": count,
                "current_packages": point.current_packages,
                "capacity": point.capacity,
                "utilization": (point.current_packages / point.capacity * 100) if point.capacity > 0 else 0
            })
    
    dropoff_stats = []
    for point_id, count in dropoff_usage:
        point = db.query(PickupPoint).filter(PickupPoint.id == point_id).first()
        if point:
            dropoff_stats.append({
                "id": point.id,
                "name": point.name,
                "dropoff_count": count,
                "current_packages": point.current_packages,
                "capacity": point.capacity,
                "utilization": (point.current_packages / point.capacity * 100) if point.capacity > 0 else 0
            })
    
    return {
        "top_pickup_points": pickup_stats,
        "top_dropoff_points": dropoff_stats,
        "total_pickup_points": db.query(PickupPoint).count(),
        "active_pickup_points": db.query(PickupPoint).filter(PickupPoint.is_active == True).count()
    }

def get_ticket_stats(db: Session) -> Dict[str, Any]:
    """Get ticket statistics"""
    
    # Total tickets
    total_tickets = db.query(Ticket).count()
    
    # Tickets by status
    status_counts = (
        db.query(Ticket.status, func.count(Ticket.id))
        .group_by(Ticket.status)
        .all()
    )
    
    status_breakdown = {status.value: count for status, count in status_counts}
    
    # Tickets by priority
    priority_counts = (
        db.query(Ticket.priority, func.count(Ticket.id))
        .group_by(Ticket.priority)
        .all()
    )
    
    priority_breakdown = {priority.value: count for priority, count in priority_counts}
    
    # Recent tickets (last 30 days)
    from datetime import datetime, timedelta
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    
    recent_tickets = (
        db.query(Ticket)
        .filter(Ticket.created_at >= thirty_days_ago)
        .count()
    )
    
    # Unassigned tickets
    unassigned_tickets = (
        db.query(Ticket)
        .filter(Ticket.assigned_to_id.is_(None))
        .filter(Ticket.status != TicketStatus.CLOSED)
        .count()
    )
    
    return {
        "total_tickets": total_tickets,
        "status_breakdown": status_breakdown,
        "priority_breakdown": priority_breakdown,
        "recent_tickets": recent_tickets,
        "unassigned_tickets": unassigned_tickets,
        "open_tickets": status_breakdown.get("open", 0) + status_breakdown.get("in_progress", 0)
    }