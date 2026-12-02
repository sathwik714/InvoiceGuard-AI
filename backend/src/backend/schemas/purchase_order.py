
from decimal import Decimal
from uuid import UUID
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PurchaseOrderLineCreate(BaseModel):
    line_number: int = Field(gt=0)
    item_code: str | None = Field(default=None, max_length=100)
    description: str = Field(min_length=1, max_length=500)
    quantity: Decimal = Field(gt=0, max_digits=12, decimal_places=3)
    unit_price: Decimal = Field(ge=0, max_digits=14, decimal_places=2)


class PurchaseOrderCreate(BaseModel):
    po_number: str = Field(min_length=1, max_length=50)
    vendor_name: str = Field(min_length=1, max_length=150)
    currency: str = Field(default="INR", min_length=3, max_length=3)
    lines: list[PurchaseOrderLineCreate] = Field(min_length=1)


class PurchaseOrderLineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    line_number: int
    item_code: str | None
    description: str
    quantity: Decimal
    unit_price: Decimal


class PurchaseOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    po_number: str
    vendor_name: str
    currency: str
    created_at: datetime
    lines: list[PurchaseOrderLineResponse]
