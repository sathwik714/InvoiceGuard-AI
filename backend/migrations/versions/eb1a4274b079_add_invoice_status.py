
"""add invoice status

Revision ID: eb1a4274b079
Revises: 7dbe3228f12e
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "eb1a4274b079"
down_revision: Union[str, Sequence[str], None] = "7dbe3228f12e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "invoices",
        sa.Column(
            "status",
            sa.String(length=16),
            server_default="received",
            nullable=False,
        ),
    )

    op.create_check_constraint(
        "invoice_status",
        "invoices",
        """
        status IN (
            'received',
            'processing',
            'pending_approval',
            'approved',
            'rejected',
            'failed'
        )
        """,
    )


def downgrade() -> None:
    op.drop_constraint(
        "invoice_status",
        "invoices",
        type_="check",
    )

    op.drop_column("invoices", "status")
