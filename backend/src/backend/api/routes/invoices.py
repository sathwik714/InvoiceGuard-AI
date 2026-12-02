from backend.schemas import invoice
from fastapi import APIRouter, HTTPException, status ,Depends ,Query
from backend.schemas.invoice import invoiceCreate , invoiceResponse ,invoiceListResponce , InvoiceStatusUpdate,InvoiceStatusHistoryResponse
from sqlalchemy.orm import Session
from backend.db.dependencies import get_db
from backend.models.invoices import Invoice
from sqlalchemy.exc import IntegrityError,SQLAlchemyError
from sqlalchemy import func,select
from uuid import UUID
from backend.models.enums import InvoiceStatus
from backend.services.invoice_lifecycle import (
  InvalidInvoiceTransition,validate_status_transition,
)
from backend.models.invoice_status_history import InvoiceStatusHistory

router = APIRouter()

@router.post(
    "/invoices",
    status_code=status.HTTP_201_CREATED,
    response_model=invoiceResponse
)
async def create_invoice(
    invoice: invoiceCreate,
    db:Session = Depends(get_db),
    limit:int = Query(default=20, ge=1, le=100),
    offset:int = Query(default=0, ge=0),
    ):
 try:
      
    # Create the invoice in the database
    db_invoice = Invoice(
        invoice_number=invoice.invoice_number,
        vendor_name=invoice.vendor_name,
        total_amount=invoice.total_amount
    )
    db.add(db_invoice)

# Insert the invoice and generate its ID/default status.
    db.flush()

# Record the initial status in the same transaction.
    initial_history = InvoiceStatusHistory(
    invoice_id=db_invoice.id,
    previous_status=None,
    new_status=db_invoice.status.value,
    actor_id=None,
)

    db.add(initial_history)

    db.commit()
    db.refresh(db_invoice)
        
    return db_invoice

 except IntegrityError as exc:
   db.rollback()
   raise HTTPException(
     status_code=status.HTTP_409_CONFLICT,
     detail="An invoice with this number already exists for this vendor.",
   )from exc

 except SQLAlchemyError as exc:
    db.rollback()
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="An error occurred while creating the invoice."
    ) from exc


@router.get(
    "/invoices",
    response_model=invoiceListResponce,
    status_code=status.HTTP_200_OK,
)
def get_invoices(
  db:Session = Depends(get_db),
  limit:int = Query(default=20, ge=1, le=100),
  offset:int = Query(default=0, ge=0),
):
  try:
    count_statement = select(func.count()).select_from(Invoice)
    total = db.scalar(count_statement)


    statement =(
      select(Invoice)
      .order_by(Invoice.created_at.desc(),Invoice.id.desc())
      .offset(offset)
      .limit(limit) 
    )
    invoices = db.scalars(statement).all()

    return invoiceListResponce(
      
      items=invoices,
      total=total or 0,
      limit=limit,
      offset=offset
    )
  except SQLAlchemyError as exc:
    raise HTTPException(
      status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
      detail="An error occurred while retrieving invoices."
    ) from exc

@router.get(
    "/invoices/{invoice_id}",
    response_model=invoiceResponse,
    status_code=status.HTTP_200_OK,
)
def get_invoice_by_id(
    invoice_id: UUID,
    db:Session = Depends(get_db),
):
  try:
    statement = select(Invoice).where(
        Invoice.id == invoice_id
    )
    invoice = db.scalar(statement)

    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found."
        )

    return invoice

  except SQLAlchemyError as exc:
    db.rollback()
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="An error occurred while retrieving the invoice."
    ) from exc


@router.patch(
  "/invoices/{invoice_id}/status",
  response_model = invoiceResponse,
  status_code=status.HTTP_200_OK,
)
def update_invoice_status(
  invoice_id:UUID,
  status_update:InvoiceStatusUpdate,
  db:Session = Depends(get_db),
):
  try:
    statement = select(Invoice).where(
      Invoice.id == invoice_id
    )
    invoice = db.scalar(statement)

    if invoice is None:
      raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Invoice not found."

      )
    validate_status_transition(
      invoice.status,
      status_update.status,
    )
    previous_status = invoice.status

    invoice.status = status_update.status

    status_history = InvoiceStatusHistory(
    invoice_id=invoice.id,
    previous_status=previous_status.value,
    new_status=status_update.status.value,
    actor_id=None,
)

    db.add(status_history)

   

    db.commit()
    db.refresh(invoice)

    return invoice

  except InvalidInvoiceTransition as exc:
    raise HTTPException(
      status_code=status.HTTP_409_CONFLICT,
      detail=str(exc),
    )from exc


@router.get(
    "/invoices/{invoice_id}/history",
    response_model=list[InvoiceStatusHistoryResponse],
)
def get_invoice_history(
    invoice_id: UUID,
    db: Session = Depends(get_db),
):
    invoice = db.get(Invoice, invoice_id)

    if invoice is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invoice not found",
        )

    statement = (
        select(InvoiceStatusHistory)
        .where(InvoiceStatusHistory.invoice_id == invoice_id)
        .order_by(
            InvoiceStatusHistory.changed_at,
            InvoiceStatusHistory.id,
        )
    )

    history = db.scalars(statement).all()

    return history