from sqlalchemy.orm import Session
from Schemas.tickets import CreateTicket,UpdateTicket,TicketResponse
from models.table import Ticket
from fastapi import APIRouter,Depends
from connection.database import get_db
from connection.response import response
from uuid import UUID

router=APIRouter()

@router.post("/tickets")
def create_ticket(ticket_data:CreateTicket,db:Session=Depends(get_db)):
    ticket=Ticket(
        title=ticket_data.title,
        description=ticket_data.description,
        status=ticket_data.status,
        priority=ticket_data.priority
    )

    try:
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
    except Exception as err:
        db.rollback()
        print("CREATE TICKET ERROR:", str(err))
        return response(
            status=False,
            message="Unable to create ticket",
            data=None,
        )

    return response(
        status=True,
        message="Ticket created successfully",
        data=TicketResponse.model_validate(ticket).model_dump(mode="json"),
    )


@router.get('/tickets')
def fetch_tickets(db:Session=Depends(get_db)):
    tickets=(
        db.query(Ticket).filter(Ticket.is_active.is_(True)).order_by(Ticket.created_at.desc())
        .all())

    return response(
        status=True,
        message="Tickets fetched successfully",
        data=[
            TicketResponse.model_validate(ticket).model_dump(mode="json")
            for ticket in tickets
        ],
    )

@router.get("/tickets/{ticket_id}")
def fetch_single_ticket(ticket_id:UUID,db:Session=Depends(get_db)):
    ticket=(
        db.query(Ticket)
        .filter(
            Ticket.id == ticket_id,
            Ticket.is_active.is_(True),
        )
        .first()
    )

    if not ticket:
        return response(
            status=False,
            message="Ticket not found",
            data=None,
        )

    return response(
        status=True,
        message="Ticket fetched successfully",
        data=TicketResponse.model_validate(ticket).model_dump(mode="json"),
    )


@router.put('/tickets/{ticket_id}')
def update_ticket(ticket_id:UUID,ticket_data:UpdateTicket,db:Session=Depends(get_db)):
    ticket=(db.query(Ticket).filter(
        Ticket.id==ticket_id,
        Ticket.is_active.is_(True),
    ).first())

    if not ticket:
        return response(
            status=False,
            message="Ticket not found",
            data=None,
        )
    update_ticket=ticket_data.model_dump(exclude_unset=True)

    if not update_ticket:
        return response(
            status=False,
            message="Please provide at least one field to update",
            data=None,
        )
    update_data = ticket_data.model_dump(exclude_unset=True)

    try:
        for field, value in update_data.items():
            setattr(ticket, field, value)

        db.commit()
        db.refresh(ticket)
    except Exception as err:
        db.rollback()
        print("UPDATE TICKET ERROR:", str(err))

    return response(
        status=True,
        message="Ticket updated successfully",
        data=TicketResponse.model_validate(ticket).model_dump(mode="json"),
    )

@router.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: UUID, db: Session = Depends(get_db)):
    ticket = (
        db.query(Ticket)
        .filter(
            Ticket.id == ticket_id,
            Ticket.is_active.is_(True),
        )
        .first()
    )

    if not ticket:
        return response(
            status=False,
            message="Ticket not found",
            data=None,
        )

    try:
        ticket.is_active = False
        db.commit()
    except Exception as err:
        db.rollback()
        print("DELETE TICKET ERROR:", str(err))
        return response(
            status=False,
            message="Unable to delete ticket",
            data=None,
        )

    return response(
        status=True,
        message="Ticket deleted successfully",
        data=None,
    )

