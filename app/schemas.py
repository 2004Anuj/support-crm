"""
Pydantic schemas define exactly what shape of JSON goes IN and OUT of each endpoint.
FastAPI uses these to auto-validate requests and auto-generate the /docs page.
"""
from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr, ConfigDict


class TicketCreate(BaseModel):
    customer_name: str
    customer_email: EmailStr
    subject: str
    description: str


class TicketCreateResponse(BaseModel):
    ticket_id: str
    created_at: datetime


class TicketListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # lets us return ORM objects directly
    ticket_id: str
    customer_name: str
    subject: str
    status: str
    created_at: datetime


class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    note_text: str
    created_at: datetime


class TicketDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    ticket_id: str
    customer_name: str
    customer_email: str
    subject: str
    description: str
    status: str
    created_at: datetime
    updated_at: datetime
    notes: List[NoteOut] = []


class TicketUpdate(BaseModel):
    status: Optional[str] = None
    notes: Optional[str] = None


class TicketUpdateResponse(BaseModel):
    success: bool
    updated_at: datetime
