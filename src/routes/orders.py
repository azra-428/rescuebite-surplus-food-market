from typing import Optional

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.db import db_lock, orders_db

router = APIRouter(prefix="/v1/orders", tags=["Orders"])


class OrderStatusUpdate(BaseModel):
    status: str
    notes: Optional[str] = None


def _problem(status: int, title: str, code: str, detail: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={"title": title, "status": status, "code": code, "detail": detail},
    )


@router.get("/{orderId}")
def get_order(orderId: str):
    """Return an order and its current lifecycle and delivery details."""
    with db_lock:
        order = orders_db.get(orderId)
        if order is None:
            return _problem(404, "Order Not Found", "NOT_FOUND", f"Order {orderId} was not found.")
        return dict(order)


@router.patch("/{orderId}/status")
def update_order_status(orderId: str, update: OrderStatusUpdate):
    """Apply the store preparation lifecycle transitions atomically."""
    requested_status = update.status.strip().upper()
    if requested_status not in {"PREPARING", "READY_FOR_COURIER"}:
        return _problem(400, "Invalid Order Status", "VALIDATION_ERROR", "status must be PREPARING or READY_FOR_COURIER.")

    with db_lock:
        order = orders_db.get(orderId)
        if order is None:
            return _problem(404, "Order Not Found", "NOT_FOUND", f"Order {orderId} was not found.")

        current_status = order.get("status")
        valid_transition = (
            (current_status == "PLACED" and requested_status == "PREPARING")
            or (current_status == "PREPARING" and requested_status == "READY_FOR_COURIER")
        )
        if not valid_transition:
            return _problem(
                409,
                "Invalid Status Transition",
                "INVALID_STATUS_TRANSITION",
                f"Cannot transition order from {current_status} to {requested_status}.",
            )

        order["status"] = requested_status
        return dict(order)
