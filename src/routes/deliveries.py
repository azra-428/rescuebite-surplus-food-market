from typing import Any, Dict, Optional
from fastapi import APIRouter, Body, HTTPException
from src.db import db_lock, orders_db

router = APIRouter(prefix="/v1/deliveries", tags=["Deliveries"])


@router.post("/{order_id}/claim")
def claim_delivery(order_id: str, payload: Optional[Dict[str, Any]] = Body(default=None)):
    courier_id = (payload or {}).get("courierId", "CUR-01")

    with db_lock:
        order = orders_db.get(order_id)
        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        if order.get("courierId") is not None or order.get("deliveryStatus") != "UNASSIGNED":
            raise HTTPException(
                status_code=409,
                detail="Delivery has already been claimed",
            )

        order["courierId"] = courier_id
        order["deliveryStatus"] = "CLAIMED"
        return order