from decimal import Decimal
from pydantic import BaseModel, Field

class invoiceCreate(BaseModel):
    Invoice_number: str = Field(min_length = 1,max_length = 50)
    vendor_name:str = Field(min_length = 1,max_length = 150)
    total_amount:Decimal = Field(gt = 0)


class invoiceResponse(BaseModel):
    message:str
    invoice_number:str
    vendor_name:str
    total_amount:Decimal