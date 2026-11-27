from pydantic import BaseModel,ConfigDict
from typing import Literal
from datetime import datetime
from uuid import UUID


Ticket_status=Literal["open", "in_progress", "closed"]
Ticket_priority=Literal["low","medium","high"]

class CreateTicket(BaseModel):
    title:str
    description:str
    priority:Ticket_priority="medium"
    status:Ticket_status="open"


class UpdateTicket(BaseModel):
    title:str | None=None
    description:str | None=None
    priority:Ticket_priority | None=None 
    status:Ticket_status | None=None


class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id:UUID
    title:str
    description:str
    priority:Ticket_priority
    status:Ticket_status
    created_at: datetime
    updated_at: datetime
    is_active: bool