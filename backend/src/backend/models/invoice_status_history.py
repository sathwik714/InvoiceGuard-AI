import uuid
from datetime import datetime

from sqlalchemy import(
    CheckConstraint,
    DateTime,
    ForeignKey,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import mapped_column,Mapped
from backend.db.base import Base

class InvoiceStatusHistory(Base):
    __tablename__ = "invoice_status_history"

    tabls_args =(
        CheckConstraint(
            """
            new_status IN(
            
            'received',
            'processing',
            'pending_approvals',
            'approved',
            'rejected',
            'failed'
            )
            """,
            name = "check_history_new_status",
         ),
    )

    id:Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    invoice_id:Mapped[uuid.UUID] = mapped_column(
         Uuid(as_uuid=True),
        ForeignKey("invoices.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    previous_status: Mapped[str | None] = mapped_column(
        String(16),
        nullable=True,
    )

    new_status: Mapped[str] = mapped_column(
        String(16),
        nullable=False,
    )

    changed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    actor_id: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )