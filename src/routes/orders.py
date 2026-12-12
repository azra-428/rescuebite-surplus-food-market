import uuid
from typing import Any, Dict
from fastapi import APIRouter, HTTPException
from src.db import db_lock, listings_db, orders_db

router = APIRouter(prefix="/v1/orders", tags=["Orders"])


@router.post("", status_code=201)
def create_order(payload: Dict[str, Any]):
    listing_id = payload.get("listingId")
    quantity = int(payload.get("quantity", 1))

    if not listing_id or quantity < 1:
        raise HTTPException(status_code=400, detail="Valid listingId and quantity are required")

    with db_lock:
        listing = listings_db.get(listing_id)
        if not listing:
            raise HTTPException(status_code=404, detail="Listing not found")

        if listing["status"] != "AVAILABLE" or listing["availableListingQuantity"] < quantity:
            raise HTTPException(
                status_code=409,
                detail={"code": "LISTING_SOLD_OUT", "message": "Listing is sold out"},
            )

        listing["availableListingQuantity"] -= quantity
        if listing["availableListingQuantity"] == 0:
            listing["status"] = "SOLD_OUT"

        order_id = f"ORD-2026-{uuid.uuid4().hex[:6].upper()}"
        qr_code = f"QR-{order_id}-{uuid.uuid4().hex[:6].upper()}"

        new_order = {
            "orderId": order_id,
            "listingId": listing_id,
            "quantity": quantity,
            "status": "CONFIRMED",
            "qrCode": qr_code,
            "deliveryStatus": "UNASSIGNED",
            "courierId": None,
        }
        orders_db[order_id] = new_order
        return new_order