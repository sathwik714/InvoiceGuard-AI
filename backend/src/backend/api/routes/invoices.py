from fastapi import APIRouter, status
from backend.schemas.invoice import invoiceCreate , invoiceResponse

router = APIRouter()

@router.post(
    "/invoices",
    status_code=status.HTTP_201_CREATED,
    response_model=invoiceResponse
)
async def create_invoice(invoice: invoiceCreate):
    return {
        "message": "Invoice created successfully",
        "invoice_number": invoice.Invoice_number,
        "vendor_name": invoice.vendor_name,
        "total_amount": str(invoice.total_amount)
    }


