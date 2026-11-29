import uuid
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    Numeric,
    String,
    UUID,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.db.base import Base

class Invoice(Base):
    __tablename__ = "invoices"

    __table_args__ = (
        CheckConstraint(
            "total_amount > 0", 
            name="check_total_amount_positive",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), 
        primary_key=True, 
        default=uuid.uuid4,
    )
    invoice_number:Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    vendor_name:Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        
    )

    total_amount:Mapped[Decimal] = mapped_column(
        Numeric(14, 2),
        nullable=False,
    )

    created_at:Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at:Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )