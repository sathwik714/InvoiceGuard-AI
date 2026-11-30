from decimal import Decimal
from pydantic import BaseModel, Field,ConfigDict
from uuid import UUID
from datetime import datetime

class invoiceCreate(BaseModel):
    invoice_number: str = Field(min_length = 1,max_length = 50)
    vendor_name:str = Field(min_length = 1,max_length = 150)
    total_amount:Decimal = Field(gt = 0)


class invoiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes = True)

    id:UUID
    invoice_number:str
    vendor_name:str
    total_amount:Decimal
    created_at:datetime
    updated_at:datetime

class invoiceListResponce(BaseModel):
    items:list[invoiceResponse]
    total:int
    limit:int
    offset:int