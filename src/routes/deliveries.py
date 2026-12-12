from typing import Any, Dict, Optional

from fastapi import APIRouter, Body
from fastapi.responses import JSONResponse

from src.db import db_lock, orders_db

router = APIRouter(prefix="/v1/deliveries", tags=["Deliveries"])


def _problem(status: int, title: str, code: str, detail: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={"title": title, "status": status, "code": code, "detail": detail},
    )


@router.get("/available")
def list_available_deliveries():
    """Return orders ready for courier pickup that have not been claimed yet."""
    with db_lock:
        return [
            dict(order)
            for order in orders_db.values()
            if order.get("status") == "READY_FOR_COURIER" and order.get("courierId") is None
        ]


@router.post("/{order_id}/claim")
def claim_delivery(order_id: str, payload: Optional[Dict[str, Any]] = Body(default=None)):
    """Atomically assign a courier to an order, preventing dual-courier race conditions."""
    courier_id = (payload or {}).get("courierId", "CUR-01")
    if not isinstance(courier_id, str) or not courier_id.strip():
        return _problem(400, "Invalid Courier", "VALIDATION_ERROR", "courierId must be a non-empty string.")

    with db_lock:
        order = orders_db.get(order_id)
        if not order:
            return _problem(404, "Order Not Found", "NOT_FOUND", f"Order {order_id} was not found.")

        if order.get("courierId") is not None or order.get("deliveryStatus") == "CLAIMED" or order.get("status") == "IN_DELIVERY":
            return _problem(
                409,
                "Delivery Already Claimed",
                "DELIVERY_ALREADY_CLAIMED",
                "Order delivery has already been claimed by another courier.",
            )

        if order.get("status") not in {"READY_FOR_COURIER", "PLACED", "CONFIRMED"}:
            return _problem(
                409,
                "Invalid Status Transition",
                "INVALID_STATUS_TRANSITION",
                f"Order in status {order.get('status')} cannot be claimed for delivery.",
            )

        order["courierId"] = courier_id
        order["deliveryStatus"] = "CLAIMED"
        order["status"] = "IN_DELIVERY"
        return dict(order)
