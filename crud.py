
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from models import SupportTicket
from schemas import TicketCreate, TicketUpdate, TicketPatch


def create_ticket(db: Session, ticket_data: TicketCreate, user_id: int):
    """Create a ticket and assign it to the logged-in user."""
    new_ticket = SupportTicket(
        title=ticket_data.title,
        description=ticket_data.description,
        category=ticket_data.category,
        priority=ticket_data.priority,
        status="Open",
        user_id=user_id
    )

    db.add(new_ticket)
    db.commit()
    db.refresh(new_ticket)

    return new_ticket


def get_user_tickets(db: Session, user_id: int):
    """Return only the tickets belonging to a particular user."""
    return (
        db.query(SupportTicket)
        .filter(SupportTicket.user_id == user_id)
        .order_by(SupportTicket.created_at.desc())
        .all()
    )


def get_ticket_by_id(db: Session, ticket_id: int):
    """Find a ticket using its ID."""
    return (
        db.query(SupportTicket)
        .filter(SupportTicket.id == ticket_id)
        .first()
    )


def update_ticket(
    db: Session,
    ticket: SupportTicket,
    ticket_data: TicketUpdate | TicketPatch
):
    """Update the fields provided by the user."""
    update_data = ticket_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(ticket, field, value)

    ticket.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(ticket)

    return ticket


def delete_ticket(db: Session, ticket: SupportTicket):
    """Delete a ticket from the database."""
    db.delete(ticket)
    db.commit()

    return True
