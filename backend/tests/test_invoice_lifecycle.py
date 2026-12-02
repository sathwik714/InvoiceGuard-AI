
import pytest

from backend.models.enums import InvoiceStatus
from backend.services.invoice_lifecycle import (
    InvalidInvoiceTransition,
    validate_status_transition,
)


def test_received_can_transition_to_processing():
    validate_status_transition(
        InvoiceStatus.RECEIVED,
        InvoiceStatus.PROCESSING,
    )


def test_processing_can_transition_to_pending_approval():
    validate_status_transition(
        InvoiceStatus.PROCESSING,
        InvoiceStatus.PENDING_APPROVAL,
    )


def test_processing_can_transition_to_failed():
    validate_status_transition(
        InvoiceStatus.PROCESSING,
        InvoiceStatus.FAILED,
    )


def test_failed_can_be_retried():
    validate_status_transition(
        InvoiceStatus.FAILED,
        InvoiceStatus.PROCESSING,
    )


def test_pending_approval_can_be_approved():
    validate_status_transition(
        InvoiceStatus.PENDING_APPROVAL,
        InvoiceStatus.APPROVED,
    )


def test_received_cannot_be_approved_directly():
    with pytest.raises(InvalidInvoiceTransition):
        validate_status_transition(
            InvoiceStatus.RECEIVED,
            InvoiceStatus.APPROVED,
        )


def test_approved_invoice_cannot_be_rejected():
    with pytest.raises(InvalidInvoiceTransition):
        validate_status_transition(
            InvoiceStatus.APPROVED,
            InvoiceStatus.REJECTED,
        )


def test_rejected_invoice_cannot_be_approved():
    with pytest.raises(InvalidInvoiceTransition):
        validate_status_transition(
            InvoiceStatus.REJECTED,
            InvoiceStatus.APPROVED,
        )
