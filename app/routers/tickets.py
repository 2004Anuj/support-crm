"""
The 4 REST endpoints required by the assignment spec:
POST /api/tickets        - create a ticket
GET  /api/tickets        - list tickets (with ?status= and ?search=)
GET  /api/tickets/{id}   - ticket detail (with its notes)
PUT  /api/tickets/{id}   - update status and/or add a note
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/api/tickets", tags=["tickets"])

VALID_STATUSES = {"Open", "In Progress", "Closed"}


def _generate_ticket_id(db: Session) -> str:
    """Simple sequential ID generator: TKT-001, TKT-002, ... with a collision guard."""
    count = db.query(models.Ticket).count() + 1
    candidate = f"TKT-{count:03d}"
    while db.query(models.Ticket).filter(models.Ticket.ticket_id == candidate).first():
        count += 1
        candidate = f"TKT-{count:03d}"
    return candidate


@router.post("", response_model=schemas.TicketCreateResponse, status_code=201)
def create_ticket(payload: schemas.TicketCreate, db: Session = Depends(get_db)):
    ticket = models.Ticket(
        ticket_id=_generate_ticket_id(db),
        customer_name=payload.customer_name,
        customer_email=payload.customer_email,
        subject=payload.subject,
        description=payload.description,
        status="Open",
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return schemas.TicketCreateResponse(ticket_id=ticket.ticket_id, created_at=ticket.created_at)


@router.get("", response_model=List[schemas.TicketListItem])
def list_tickets(
    status: Optional[str] = Query(None, description="Filter: Open, In Progress, Closed"),
    search: Optional[str] = Query(None, description="Search name, ID, email, subject, description"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Ticket)

    if status:
        if status not in VALID_STATUSES:
            raise HTTPException(400, f"Invalid status. Must be one of {sorted(VALID_STATUSES)}")
        query = query.filter(models.Ticket.status == status)

    if search:
        like = f"%{search}%"
        query = query.filter(
            or_(
                models.Ticket.customer_name.ilike(like),
                models.Ticket.ticket_id.ilike(like),
                models.Ticket.customer_email.ilike(like),
                models.Ticket.subject.ilike(like),
                models.Ticket.description.ilike(like),
            )
        )

    return query.order_by(models.Ticket.created_at.desc()).all()


@router.get("/{ticket_id}", response_model=schemas.TicketDetail)
def get_ticket(ticket_id: str, db: Session = Depends(get_db)):
    ticket = db.query(models.Ticket).filter(models.Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket not found")
    return ticket


@router.put("/{ticket_id}", response_model=schemas.TicketUpdateResponse)
def update_ticket(ticket_id: str, payload: schemas.TicketUpdate, db: Session = Depends(get_db)):
    ticket = db.query(models.Ticket).filter(models.Ticket.ticket_id == ticket_id).first()
    if not ticket:
        raise HTTPException(404, "Ticket not found")

    if payload.status is not None:
        if payload.status not in VALID_STATUSES:
            raise HTTPException(400, f"Invalid status. Must be one of {sorted(VALID_STATUSES)}")
        ticket.status = payload.status

    if payload.notes:
        db.add(models.Note(ticket_id=ticket.id, note_text=payload.notes))

    db.commit()
    db.refresh(ticket)
    return schemas.TicketUpdateResponse(success=True, updated_at=ticket.updated_at)
