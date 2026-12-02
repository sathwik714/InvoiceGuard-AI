from fastapi import FastAPI,status
from backend.api.routes import health, invoices
from backend.api.routes import purchase_orders

app = FastAPI(
    title = "InvoiceGuard AI",
    description = "AI powered invoice processing and fraud detection system.",
    version = "0.1.0"
)


app.include_router(
    health.router,
    prefix="/api/v1",
    tags=["Health"]
)

app.include_router(
    invoices.router,
    prefix = "/api/v1",
    tags = ["Invoices"]
)

app.include_router(
    purchase_orders.router,
    prefix="/api/v1/purchase-orders",
    tags=["Purchase Orders"],
)