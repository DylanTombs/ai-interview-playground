"""Order endpoints: create (which triggers allocation) and lookup."""
from typing import List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from fulfillment.core.exceptions import FulfillmentError
from fulfillment.models.order import OrderLine

router = APIRouter(prefix="/orders", tags=["orders"])


class OrderLineRequest(BaseModel):
    sku_id: str
    quantity: int


class CreateOrderRequest(BaseModel):
    customer_id: str
    lines: List[OrderLineRequest]


@router.post("")
def create_order(request: CreateOrderRequest) -> dict:
    from fulfillment.api.app import allocation_service, order_service

    lines = [OrderLine(sku_id=l.sku_id, quantity=l.quantity) for l in request.lines]
    order = order_service.create_order(request.customer_id, lines)
    if order is None:
        raise HTTPException(status_code=400, detail="order must have at least one line")

    try:
        allocated = allocation_service.allocate_order(order)
    except FulfillmentError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc

    return _serialize_order(allocated)


@router.get("/{order_id}")
def get_order(order_id: str) -> dict:
    from fulfillment.api.app import order_service

    order = order_service.get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail=f"order {order_id} not found")
    return _serialize_order(order)


@router.post("/{order_id}/cancel")
def cancel_order(order_id: str) -> dict:
    from fulfillment.api.app import order_service

    order = order_service.cancel_order(order_id)
    return _serialize_order(order) if order else {"cancelled": False}


def _serialize_order(order) -> dict:
    return {
        "id": order.id,
        "customer_id": order.customer_id,
        "status": order.status.value,
        "lines": [{"sku_id": l.sku_id, "quantity": l.quantity} for l in order.lines],
        "created_at": order.created_at.isoformat(),
    }
