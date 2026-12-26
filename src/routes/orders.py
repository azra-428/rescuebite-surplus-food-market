from datetime import datetime, timedelta, timezone
import secrets
from typing import Any, Dict, Optional
import uuid

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from src.db import db_lock, listings_db, orders_db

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

@router.get("")
def list_orders(
    storeId: Optional[str] = None,
    status: Optional[str] = None,
):
    results = []
    for order in orders_db.values():
        if status and order.get("status") != status:
            continue

        if storeId:
            order_store_id = order.get("storeId")
            if not order_store_id:
                listing = listings_db.get(order.get("listingId"), {})
                order_store_id = listing.get("store", {}).get("storeId")
            if order_store_id != storeId:
                continue

        results.append(order)
    return results
@router.post("", status_code=201)
def create_order(payload: Dict[str, Any]):
    """Atomically reserve stock and create an order with a single-use QR token."""
    listing_id = payload.get("listingId")
    try:
        quantity = int(payload.get("quantity", 1))
    except (TypeError, ValueError):
        return _problem(400, "Invalid Quantity", "VALIDATION_ERROR", "quantity must be a positive integer.")

    if not listing_id or quantity < 1:
        return _problem(400, "Invalid Order Request", "VALIDATION_ERROR", "Valid listingId and quantity are required.")

    with db_lock:
        listing = listings_db.get(listing_id)
        if not listing:
            return _problem(404, "Listing Not Found", "NOT_FOUND", f"Listing {listing_id} was not found.")

        if listing.get("status") != "AVAILABLE" or listing.get("availableListingQuantity", 0) < quantity:
            return _problem(
                409,
                "Listing Sold Out",
                "LISTING_SOLD_OUT",
                "Requested surplus food listing is depleted or has insufficient quantity.",
            )

        listing["availableListingQuantity"] -= quantity
        if listing["availableListingQuantity"] == 0:
            listing["status"] = "SOLD_OUT"

        now = datetime.now(timezone.utc)
        default_start = (now - timedelta(minutes=5)).isoformat().replace("+00:00", "Z")
        default_end = (now + timedelta(hours=2)).isoformat().replace("+00:00", "Z")
        order_id = f"ORD-2026-{uuid.uuid4().hex[:6].upper()}"
        qr_token = f"QR-{secrets.token_urlsafe(18)}"
        unit_weight = float(listing.get("estimatedWeightKg", 1.0))
        unit_price = float(listing.get("discountedPrice", 0.0))

        new_order = {
            "orderId": order_id,
            "listingId": listing_id,
            "customerId": payload.get("customerId", "CUST-01"),
            "courierId": None,
            "quantity": quantity,
            "totalPrice": round(unit_price * quantity, 2),
            "totalWeightKg": round(unit_weight * quantity, 2),
            "estimatedWeightSavedKg": round(unit_weight * quantity, 2),
            "status": "PLACED",
            "deliveryStatus": "UNASSIGNED",
            "deliveryStart": listing.get("deliveryStart") or default_start,
            "deliveryEnd": listing.get("deliveryEnd") or default_end,
            "deliveryQrToken": qr_token,
            "qrCode": qr_token,
            "isRedeemed": False,
            "deliveredAt": None,
            "notes": payload.get("notes"),
            "createdAt": now.isoformat().replace("+00:00", "Z"),
        }
        orders_db[order_id] = new_order
        return dict(new_order)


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
        if update.notes is not None:
            order["notes"] = update.notes
        return dict(order)
