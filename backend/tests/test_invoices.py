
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

