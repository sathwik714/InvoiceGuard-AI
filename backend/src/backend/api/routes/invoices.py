from backend.schemas import invoice
from fastapi import APIRouter, HTTPException, status ,Depends ,Query
from backend.schemas.invoice import invoiceCreate , invoiceResponse ,invoiceListResponce
from sqlalchemy.orm import Session
from backend.db.dependencies import get_db
from backend.models.invoices import Invoice
from sqlalchemy.exc import IntegrityError,SQLAlchemyError
from sqlalchemy import func,select
from uuid import UUID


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


