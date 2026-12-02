from backend.models.enums import InvoiceStatus




ALLOWED_TRANSITIONS = {
    InvoiceStatus.RECEIVED: {
        InvoiceStatus.PROCESSING,
    },
    InvoiceStatus.PROCESSING: {
        InvoiceStatus.PENDING_APPROVAL,
        InvoiceStatus.FAILED,
    },
    InvoiceStatus.PENDING_APPROVAL: {
        InvoiceStatus.APPROVED,
        InvoiceStatus.REJECTED,
    },
    InvoiceStatus.FAILED: {
        InvoiceStatus.PROCESSING,
    },
    InvoiceStatus.APPROVED: set(),
    InvoiceStatus.REJECTED: set(),
}


class InvalidInvoiceTransition(Exception):
    """Raised when an invoice status transition is not permitted."""


def validate_status_transition(
    current_status: InvoiceStatus,
    new_status: InvoiceStatus,
) -> None:
    """Validate whether an invoice status transition is allowed."""

    allowed_statuses = ALLOWED_TRANSITIONS[current_status]

    if new_status not in allowed_statuses:
        raise InvalidInvoiceTransition(
            f"Cannot transition invoice from "
            f"'{current_status.value}' to '{new_status.value}'."
        )
