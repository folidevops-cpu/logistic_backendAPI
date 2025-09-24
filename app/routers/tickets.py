from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user, get_current_admin_user
from app.models.user import User
from app.models.ticket import TicketStatus, TicketPriority, TicketCategory
from app.schemas.ticket import (
    TicketCreate, 
    TicketUpdate, 
    TicketResponse, 
    TicketListResponse,
    TicketStatusUpdate,
    TicketAssignment
)
from app.crud.ticket import ticket as crud_ticket

router = APIRouter()

# Customer endpoints
@router.post("/", response_model=TicketResponse)
def create_ticket(
    ticket_in: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new support ticket"""
    ticket = crud_ticket.create(db, obj_in=ticket_in, customer_id=current_user.id)
    ticket_with_details = crud_ticket.get_with_details(db, ticket_id=ticket.id)
    
    # Build response with customer details
    response = TicketResponse.model_validate(ticket_with_details)
    response.customer_name = f"{current_user.first_name} {current_user.last_name}"
    response.customer_email = current_user.email
    
    if ticket_with_details.assigned_to:
        response.assigned_to_name = f"{ticket_with_details.assigned_to.first_name} {ticket_with_details.assigned_to.last_name}"
    
    if ticket_with_details.shipment:
        response.shipment_tracking_number = ticket_with_details.shipment.tracking_number
    
    return response

@router.get("/mine", response_model=List[TicketListResponse])
def read_my_tickets(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[TicketStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get current user's tickets"""
    if status_filter:
        # Get by status and filter by customer
        all_status_tickets = crud_ticket.get_by_status(db, status=status_filter, skip=0, limit=1000)
        tickets = [t for t in all_status_tickets if t.customer_id == current_user.id][skip:skip+limit]
    else:
        tickets = crud_ticket.get_by_customer(db, customer_id=current_user.id, skip=skip, limit=limit)
    
    response_tickets = []
    for ticket in tickets:
        ticket_response = TicketListResponse(
            id=ticket.id,
            title=ticket.title,
            status=ticket.status,
            priority=ticket.priority,
            category=ticket.category,
            customer_name=f"{current_user.first_name} {current_user.last_name}",
            assigned_to_name=f"{ticket.assigned_to.first_name} {ticket.assigned_to.last_name}" if ticket.assigned_to else None,
            created_at=ticket.created_at,
            updated_at=ticket.updated_at
        )
        response_tickets.append(ticket_response)
    
    return response_tickets

@router.get("/{ticket_id}", response_model=TicketResponse)
def read_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get ticket by ID (customer can only view their own tickets)"""
    ticket = crud_ticket.get_with_details(db, ticket_id=ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    # Check if user has access to this ticket
    if ticket.customer_id != current_user.id:
        # Allow admins to view any ticket
        if current_user.role.value != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
    
    # Build response with details
    response = TicketResponse.model_validate(ticket)
    response.customer_name = f"{ticket.customer.first_name} {ticket.customer.last_name}"
    response.customer_email = ticket.customer.email
    
    if ticket.assigned_to:
        response.assigned_to_name = f"{ticket.assigned_to.first_name} {ticket.assigned_to.last_name}"
    
    if ticket.shipment:
        response.shipment_tracking_number = ticket.shipment.tracking_number
    
    return response

# Admin only endpoints
@router.get("/", response_model=List[TicketListResponse])
def read_all_tickets(
    skip: int = 0,
    limit: int = 100,
    status_filter: Optional[TicketStatus] = Query(None),
    priority_filter: Optional[TicketPriority] = Query(None),
    category_filter: Optional[TicketCategory] = Query(None),
    assigned_to_me: bool = Query(False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get all tickets with filters (admin only)"""
    if assigned_to_me:
        tickets = crud_ticket.get_assigned_to(db, assigned_to_id=current_user.id, skip=skip, limit=limit)
    elif status_filter:
        tickets = crud_ticket.get_by_status(db, status=status_filter, skip=skip, limit=limit)
    elif priority_filter:
        tickets = crud_ticket.get_by_priority(db, priority=priority_filter, skip=skip, limit=limit)
    elif category_filter:
        tickets = crud_ticket.get_by_category(db, category=category_filter, skip=skip, limit=limit)
    else:
        tickets = crud_ticket.get_multi_with_details(db, skip=skip, limit=limit)
    
    response_tickets = []
    for ticket in tickets:
        ticket_response = TicketListResponse(
            id=ticket.id,
            title=ticket.title,
            status=ticket.status,
            priority=ticket.priority,
            category=ticket.category,
            customer_name=f"{ticket.customer.first_name} {ticket.customer.last_name}",
            assigned_to_name=f"{ticket.assigned_to.first_name} {ticket.assigned_to.last_name}" if ticket.assigned_to else None,
            created_at=ticket.created_at,
            updated_at=ticket.updated_at
        )
        response_tickets.append(ticket_response)
    
    return response_tickets

@router.put("/{ticket_id}", response_model=TicketResponse)
def update_ticket(
    ticket_id: int,
    ticket_in: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update ticket (admin only)"""
    ticket = crud_ticket.get(db, id=ticket_id)
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    ticket = crud_ticket.update(db, db_obj=ticket, obj_in=ticket_in)
    
    # Get updated ticket with details
    ticket_with_details = crud_ticket.get_with_details(db, ticket_id=ticket.id)
    
    # Build response with details
    response = TicketResponse.model_validate(ticket_with_details)
    response.customer_name = f"{ticket_with_details.customer.first_name} {ticket_with_details.customer.last_name}"
    response.customer_email = ticket_with_details.customer.email
    
    if ticket_with_details.assigned_to:
        response.assigned_to_name = f"{ticket_with_details.assigned_to.first_name} {ticket_with_details.assigned_to.last_name}"
    
    if ticket_with_details.shipment:
        response.shipment_tracking_number = ticket_with_details.shipment.tracking_number
    
    return response

@router.patch("/{ticket_id}/assign")
def assign_ticket(
    ticket_id: int,
    assignment: TicketAssignment,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Assign ticket to admin user (admin only)"""
    ticket = crud_ticket.assign_ticket(
        db,
        ticket_id=ticket_id,
        assigned_to_id=assignment.assigned_to_id,
        admin_notes=assignment.admin_notes
    )
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    return {"message": "Ticket assigned successfully"}

@router.patch("/{ticket_id}/status")
def update_ticket_status(
    ticket_id: int,
    status_update: TicketStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Update ticket status (admin only)"""
    ticket = crud_ticket.update_status(
        db,
        ticket_id=ticket_id,
        status=status_update.status,
        admin_notes=status_update.admin_notes,
        resolution=status_update.resolution
    )
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    return {"message": "Ticket status updated successfully"}

@router.patch("/{ticket_id}/close")
def close_ticket(
    ticket_id: int,
    resolution: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Close ticket with resolution (admin only)"""
    ticket = crud_ticket.close_ticket(db, ticket_id=ticket_id, resolution=resolution)
    
    if not ticket:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ticket not found"
        )
    
    return {"message": "Ticket closed successfully"}

@router.get("/statistics/overview")
def get_ticket_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    """Get ticket statistics (admin only)"""
    return crud_ticket.get_statistics(db)