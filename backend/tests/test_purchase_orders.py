from decimal import Decimal

from backend.models.purchase_orders import PurchaseOrder, PurchaseOrderLine

def test_create_purchase_order(client):
    response = client.post(
        "/api/v1/purchase-orders",
        json={
            "po_number": "PO-1001",
            "vendor_name": "Test Vendor",
            "currency": "INR",
            "lines": [
                {
                    "line_number": 1,
                    "item_code": "KB-001",
                    "description": "Keyboard",
                    "quantity": "10.000",
                    "unit_price": "800.00",
                },
                {
                    "line_number": 2,
                    "item_code": "MS-001",
                    "description": "Mouse",
                    "quantity": "10.000",
                    "unit_price": "500.00",
                },
            ],
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["po_number"] == "PO-1001"
    assert data["vendor_name"] == "Test Vendor"
    assert data["currency"] == "INR"
    assert len(data["lines"]) == 2

    assert data["lines"][0]["description"] == "Keyboard"
    assert data["lines"][0]["quantity"] == "10.000"
    assert data["lines"][0]["unit_price"] == "800.00"


def test_create_purchase_order_without_lines_returns_422(client):
    response = client.post(
        "/api/v1/purchase-orders",
        json={
            "po_number": "PO-EMPTY",
            "vendor_name": "Test Vendor",
            "lines": [],
        },
    )

    assert response.status_code == 422



def test_create_purchase_order_with_zero_quantity_returns_422(client):
    response = client.post(
        "/api/v1/purchase-orders",
        json={
            "po_number": "PO-ZERO",
            "vendor_name": "Test Vendor",
            "lines": [
                {
                    "line_number": 1,
                    "description": "Keyboard",
                    "quantity": "0",
                    "unit_price": "800.00",
                }
            ],
        },
    )

    assert response.status_code == 422


def test_create_purchase_order_with_duplicate_line_numbers_returns_409(
    client,
):
    response = client.post(
        "/api/v1/purchase-orders",
        json={
            "po_number": "PO-DUP-LINE",
            "vendor_name": "Test Vendor",
            "lines": [
                {
                    "line_number": 1,
                    "description": "Keyboard",
                    "quantity": "10",
                    "unit_price": "800.00",
                },
                {
                    "line_number": 1,
                    "description": "Mouse",
                    "quantity": "10",
                    "unit_price": "500.00",
                },
            ],
        },
    )

    assert response.status_code == 409