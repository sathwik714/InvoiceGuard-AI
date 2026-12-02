
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from backend.db.dependencies import get_db
from backend.models.purchase_orders import (
    PurchaseOrder,
    PurchaseOrderLine,
)
from backend.schemas.purchase_order import (
    PurchaseOrderCreate,
    PurchaseOrderResponse,
)

router = APIRouter()


@router.post(
    "",
    response_model=PurchaseOrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_purchase_order(
    po_data: PurchaseOrderCreate,
    db: Session = Depends(get_db),
):
    try:
        purchase_order = PurchaseOrder(
            po_number=po_data.po_number,
            vendor_name=po_data.vendor_name,
            currency=po_data.currency,
        )

        db.add(purchase_order)
        db.flush()

        lines = [
            PurchaseOrderLine(
                purchase_order_id=purchase_order.id,
                line_number=line.line_number,
                item_code=line.item_code,
                description=line.description,
                quantity=line.quantity,
                unit_price=line.unit_price,
            )
            for line in po_data.lines
        ]

        db.add_all(lines)
        db.commit()
        db.refresh(purchase_order)

        return PurchaseOrderResponse(
            id=purchase_order.id,
            po_number=purchase_order.po_number,
            vendor_name=purchase_order.vendor_name,
            currency=purchase_order.currency,
            created_at=purchase_order.created_at,
            lines=lines,
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Purchase order or line number already exists",
        )

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create purchase order",
        )
