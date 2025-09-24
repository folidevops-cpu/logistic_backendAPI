from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from app.crud.base import CRUDBase
from app.models.ticket import Ticket, TicketStatus, TicketPriority, TicketCategory
from app.models.user import User
from app.models.shipment import Shipment
from app.schemas.ticket import TicketCreate, TicketUpdate

class CRUDTicket(CRUDBase[Ticket, TicketCreate, TicketUpdate]):
    def create(self, db: Session, *, obj_in: TicketCreate, customer_id: int) -> Ticket:
        db_obj = Ticket(
            title=obj_in.title,
            description=obj_in.description,
            category=obj_in.category,
            priority=obj_in.priority,
            customer_id=customer_id,
            shipment_id=obj_in.shipment_id,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_by_customer(
        self, db: Session, *, customer_id: int, skip: int = 0, limit: int = 100
    ) -> List[Ticket]:
        return (
            db.query(Ticket)
            .options(
                joinedload(Ticket.customer),
                joinedload(Ticket.assigned_to),
                joinedload(Ticket.shipment)
            )
            .filter(Ticket.customer_id == customer_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_assigned_to(
        self, db: Session, *, assigned_to_id: int, skip: int = 0, limit: int = 100
    ) -> List[Ticket]:
        return (
            db.query(Ticket)
            .options(
                joinedload(Ticket.customer),
                joinedload(Ticket.assigned_to),
                joinedload(Ticket.shipment)
            )
            .filter(Ticket.assigned_to_id == assigned_to_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_status(
        self, db: Session, *, status: TicketStatus, skip: int = 0, limit: int = 100
    ) -> List[Ticket]:
        return (
            db.query(Ticket)
            .options(
                joinedload(Ticket.customer),
                joinedload(Ticket.assigned_to),
                joinedload(Ticket.shipment)
            )
            .filter(Ticket.status == status)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_priority(
        self, db: Session, *, priority: TicketPriority, skip: int = 0, limit: int = 100
    ) -> List[Ticket]:
        return (
            db.query(Ticket)
            .options(
                joinedload(Ticket.customer),
                joinedload(Ticket.assigned_to),
                joinedload(Ticket.shipment)
            )
            .filter(Ticket.priority == priority)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_category(
        self, db: Session, *, category: TicketCategory, skip: int = 0, limit: int = 100
    ) -> List[Ticket]:
        return (
            db.query(Ticket)
            .filter(Ticket.category == category)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_shipment(
        self, db: Session, *, shipment_id: int, skip: int = 0, limit: int = 100
    ) -> List[Ticket]:
        return (
            db.query(Ticket)
            .options(
                joinedload(Ticket.customer),
                joinedload(Ticket.assigned_to),
                joinedload(Ticket.shipment)
            )
            .filter(Ticket.shipment_id == shipment_id)
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_with_details(self, db: Session, *, ticket_id: int) -> Optional[Ticket]:
        return (
            db.query(Ticket)
            .options(
                joinedload(Ticket.customer),
                joinedload(Ticket.assigned_to),
                joinedload(Ticket.shipment)
            )
            .filter(Ticket.id == ticket_id)
            .first()
        )

    def get_multi_with_details(
        self, db: Session, *, skip: int = 0, limit: int = 100
    ) -> List[Ticket]:
        return (
            db.query(Ticket)
            .options(
                joinedload(Ticket.customer),
                joinedload(Ticket.assigned_to),
                joinedload(Ticket.shipment)
            )
            .offset(skip)
            .limit(limit)
            .all()
        )

    def assign_ticket(
        self, db: Session, *, ticket_id: int, assigned_to_id: int, admin_notes: str = None
    ) -> Optional[Ticket]:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return None
        
        ticket.assigned_to_id = assigned_to_id
        if admin_notes:
            ticket.admin_notes = admin_notes
        
        db.commit()
        db.refresh(ticket)
        return ticket

    def update_status(
        self, 
        db: Session, 
        *, 
        ticket_id: int, 
        status: TicketStatus,
        admin_notes: str = None,
        resolution: str = None
    ) -> Optional[Ticket]:
        ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
        if not ticket:
            return None
        
        ticket.status = status
        if admin_notes:
            ticket.admin_notes = admin_notes
        if resolution:
            ticket.resolution = resolution
        
        db.commit()
        db.refresh(ticket)
        return ticket

    def close_ticket(
        self, db: Session, *, ticket_id: int, resolution: str = None
    ) -> Optional[Ticket]:
        return self.update_status(
            db, 
            ticket_id=ticket_id, 
            status=TicketStatus.CLOSED,
            resolution=resolution
        )

    def get_statistics(self, db: Session) -> dict:
        """Get ticket statistics for admin dashboard"""
        total_tickets = db.query(Ticket).count()
        open_tickets = db.query(Ticket).filter(Ticket.status == TicketStatus.OPEN).count()
        in_progress_tickets = db.query(Ticket).filter(Ticket.status == TicketStatus.IN_PROGRESS).count()
        resolved_tickets = db.query(Ticket).filter(Ticket.status == TicketStatus.RESOLVED).count()
        closed_tickets = db.query(Ticket).filter(Ticket.status == TicketStatus.CLOSED).count()
        
        # Priority breakdown
        urgent_tickets = db.query(Ticket).filter(Ticket.priority == TicketPriority.URGENT).count()
        high_tickets = db.query(Ticket).filter(Ticket.priority == TicketPriority.HIGH).count()
        
        return {
            "total": total_tickets,
            "open": open_tickets,
            "in_progress": in_progress_tickets,
            "resolved": resolved_tickets,
            "closed": closed_tickets,
            "urgent": urgent_tickets,
            "high": high_tickets
        }

ticket = CRUDTicket(Ticket)