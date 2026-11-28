from fastapi import FastAPI,status
from backend.schemas.invoice import invoiceCreate


app = FastAPI(
    title = "InvoiceGuard AI",
    description = "AI powered invoice processing and fraud detection system.",
    version = "0.1.0"
)



@app.get("/api/health",status_code=status.HTTP_200_OK)
async def health_check():
    return{
        "status":"ok",
        "application":"InvoiceGuard AI",
        "version":"0.1.0"
    }


@app.post("/api/v1/invoices")
async def create_invoice(invoice:invoiceCreate):
    return{
        "message":"Invoice created successfully",
        "invoice_number": invoice.Invoice_number,
        "vendor_name": invoice.vendor_name,
        "total_amount":str(invoice.total_amount)
    }
