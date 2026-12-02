from sqlalchemy import select
from uuid import UUID,uuid4

from backend.models.invoice_status_history import InvoiceStatusHistory
def test_health_check(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_invoice(client):
    payload = {
        "invoice_number": "INV-TEST-001",
        "vendor_name": "Test Vendor",
        "total_amount": "12500.50",
    }

    response = client.post(
        "/api/v1/invoices",
        json=payload,
    )


   
    

    assert response.status_code == 201

    data = response.json()

    assert data["invoice_number"] == "INV-TEST-001"
    assert data["vendor_name"] == "Test Vendor"
    assert data["id"] is not None
    assert data["created_at"] is not None


def test_create_invoice_rejects_negative_amount(client):
    payload = {
        "invoice_number": "INV-TEST-002",
        "vendor_name": "Test Vendor",
        "total_amount": "-500",
    }

    response = client.post(
        "/api/v1/invoices",
        json=payload,
    )

    assert response.status_code == 422



def test_get_invoice_by_id(client):
    # First, create an invoice.
    payload = {
        "invoice_number": "INV-GET-001",
        "vendor_name": "Retrieval Vendor",
        "total_amount": "7500.00",
    }

    create_response = client.post(
        "/api/v1/invoices",
        json=payload,
    )

    invoice_id = create_response.json()["id"]

    # Retrieve the invoice using its generated UUID.
    response = client.get(f"/api/v1/invoices/{invoice_id}")

    assert response.status_code == 200
    assert response.json()["id"] == invoice_id
    assert response.json()["invoice_number"] == "INV-GET-001"


def test_get_nonexistent_invoice_returns_404(client):
    nonexistent_id = "00000000-0000-0000-0000-000000000001"

    response = client.get(
        f"/api/v1/invoices/{nonexistent_id}"
    )

    assert response.status_code == 404


def test_list_invoices_with_pagination(client):
    # Create two invoices.
    for number in range(2):
        payload = {
            "invoice_number": f"INV-PAGE-00{number + 1}",
            "vendor_name": "Pagination Vendor",
            "total_amount": "1000.00",
        }

        create_response = client.post(
            "/api/v1/invoices",
            json=payload,
        )

        assert create_response.status_code == 201

    # Request only one invoice.
    response = client.get(
        "/api/v1/invoices",
        params={"limit": 1, "offset": 0},
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["items"]) == 1
    assert data["total"] == 2
    assert data["limit"] == 1
    assert data["offset"] == 0


def test_get_invoice_with_invalid_uuid_returns_422(client):
    response = client.get("/api/v1/invoices/not-a-valid-uuid")

    assert response.status_code == 422



def test_list_invoices_rejects_zero_limit(client):
    response = client.get(
        "/api/v1/invoices",
        params={"limit": 0},
    )

    assert response.status_code == 422


def test_list_invoices_rejects_limit_above_100(client):
    response = client.get(
        "/api/v1/invoices",
        params={"limit": 101},
    )

    assert response.status_code == 422



def test_list_invoices_with_large_offset_returns_empty_items(client):
    response = client.get(
        "/api/v1/invoices",
        params={"limit": 20, "offset": 100},
    )

    assert response.status_code == 200

    data = response.json()

    assert data["items"] == []
    assert data["total"] == 0
    assert data["limit"] == 20
    assert data["offset"] == 100


def test_create_duplicate_invoice_returns_409(client):
    invoice_data = {
        "invoice_number": "INV-100",
        "vendor_name": "ABC Ltd",
        "total_amount": "1500.00",
    }

    first_response = client.post(
        "/api/v1/invoices",
        json=invoice_data,
    )

    second_response = client.post(
        "/api/v1/invoices",
        json=invoice_data,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_same_invoice_number_different_vendors_allowed(client):
    first_invoice = {
        "invoice_number": "INV-200",
        "vendor_name": "ABC Ltd",
        "total_amount": "1500.00",
    }

    second_invoice = {
        "invoice_number": "INV-200",
        "vendor_name": "XYZ Ltd",
        "total_amount": "2000.00",
    }

    first_response = client.post(
        "/api/v1/invoices",
        json=first_invoice,
    )

    second_response = client.post(
        "/api/v1/invoices",
        json=second_invoice,
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201



def test_update_invoice_status_to_processing(client):
    create_response = client.post(
        "/api/v1/invoices",
        json={
            "invoice_number": "INV-STATUS-1",
            "vendor_name": "Status Test Vendor",
            "total_amount": "1000.00",
        },
    )

    invoice_id = UUID(create_response.json()["id"])

    response = client.patch(
        f"/api/v1/invoices/{invoice_id}/status",
        json={"status": "processing"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "processing"


def test_invalid_invoice_status_transition_returns_409(client,db_session):
    create_response = client.post(
        "/api/v1/invoices",
        json={
            "invoice_number": "INV-STATUS-2",
            "vendor_name": "Status Test Vendor",
            "total_amount": "1000.00",
        },
    )

    invoice_id = UUID(create_response.json()["id"])

    response = client.patch(
        f"/api/v1/invoices/{invoice_id}/status",
        json={"status": "approved"},
    )

    assert response.status_code == 409

    invoice_id = UUID(create_response.json()["id"])

    history = db_session.scalars(
        select(InvoiceStatusHistory).where(
            InvoiceStatusHistory.invoice_id == invoice_id
        )
    ).all()

    assert len(history) == 1
    assert history[0].previous_status is None
    assert history[0].new_status == "received" 


def test_update_status_for_missing_invoice_returns_404(client):
    response = client.patch(
        "/api/v1/invoices/00000000-0000-0000-0000-000000000001/status",
        json={"status": "processing"},
    )

    assert response.status_code == 404


def test_update_invoice_with_unknown_status_returns_422(client):
    create_response = client.post(
        "/api/v1/invoices",
        json={
            "invoice_number": "INV-STATUS-3",
            "vendor_name": "Status Test Vendor",
            "total_amount": "1000.00",
        },
    )

    invoice_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/invoices/{invoice_id}/status",
        json={"status": "something_random"},
    )

    assert response.status_code == 422



def test_invoice_creation_records_initial_status(client, db_session):
    response = client.post(
        "/api/v1/invoices",
        json={
            "invoice_number": "INV-AUDIT-1",
            "vendor_name": "Audit Test Vendor",
            "total_amount": "1000.00",
        },
    )

    assert response.status_code == 201

    invoice_id = response.json()["id"]

    history = db_session.scalars(
        select(InvoiceStatusHistory).where(
            InvoiceStatusHistory.invoice_id == invoice_id
        )
    ).all()

    assert len(history) == 1
    assert history[0].previous_status is None
    assert history[0].new_status == "received"


def test_status_update_records_history(client, db_session):
    create_response = client.post(
        "/api/v1/invoices",
        json={
            "invoice_number": "INV-AUDIT-2",
            "vendor_name": "Audit Test Vendor",
            "total_amount": "1000.00",
        },
    )

    invoice_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/invoices/{invoice_id}/status",
        json={"status": "processing"},
    )

    assert update_response.status_code == 200

    history = db_session.scalars(
        select(InvoiceStatusHistory)
        .where(InvoiceStatusHistory.invoice_id == invoice_id)
        .order_by(InvoiceStatusHistory.changed_at)
    ).all()

    assert len(history) == 2
    assert history[0].new_status == "received"
    assert history[1].previous_status == "received"
    assert history[1].new_status == "processing"



def test_get_invoice_history_returns_status_records(client):
    create_response = client.post(
        "/api/v1/invoices",
        json={
            "invoice_number": "INV-HISTORY-1",
            "vendor_name": "History Test Vendor",
            "total_amount": "1000.00",
        },
    )

    assert create_response.status_code == 201

    invoice_id = create_response.json()["id"]

    update_response = client.patch(
        f"/api/v1/invoices/{invoice_id}/status",
        json={"status": "processing"},
    )

    assert update_response.status_code == 200

    history_response = client.get(
        f"/api/v1/invoices/{invoice_id}/history"
    )

    assert history_response.status_code == 200

    history = history_response.json()

    assert len(history) == 2

    transitions = {
        (record["previous_status"], record["new_status"])
        for record in history
    }

    assert (None, "received") in transitions
    assert ("received", "processing") in transitions




def test_get_invoice_history_for_missing_invoice_returns_404(client):
    missing_invoice_id = uuid4()

    response = client.get(
        f"/api/v1/invoices/{missing_invoice_id}/history"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Invoice not found"