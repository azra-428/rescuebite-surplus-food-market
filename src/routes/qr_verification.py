"""Courier QR handover verification (Sprint 3, US-07 / FR-07).

Expects order creation (US-04) to save an unpredictable deliveryQrToken,
and courier claiming (US-06) to set courierId and status=IN_DELIVERY.
"""

import hmac
import os
from datetime import datetime, timezone
from typing import Any

import jwt
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from src.db import db_lock, orders_db

router = APIRouter(prefix="/v1/deliveries", tags=["Deliveries"])


def _problem(status: int, title: str, code: str, detail: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={"title": title, "status": status, "code": code, "detail": detail},
        headers={"WWW-Authenticate": "Bearer"} if status == 401 else None,
    )


def _authenticated_courier(request: Request) -> tuple[str | None, JSONResponse | None]:
    """Validate a signed HS256 JWT and return its courier subject.

    The JWT signing key must come from the environment, never a hard-coded value.
    Team integration: coordinate the claim names and signing key with the auth owner.
    """
    auth_header = request.headers.get("authorization", "")
    scheme, separator, token = auth_header.partition(" ")
    if not separator or scheme.lower() != "bearer" or not token.strip():
        return None, _problem(401, "Unauthorized", "UNAUTHORIZED", "A Bearer token is required.")

    secret = os.environ.get("RESCUEBITE_JWT_SECRET")
    if not secret:
        return None, _problem(
            503, "Authentication Not Configured", "AUTH_CONFIGURATION_MISSING",
            "The JWT verification key is not configured on the server.",
        )

    try:
        claims = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            options={"require": ["sub", "exp"]},
        )
    except jwt.PyJWTError:
        return None, _problem(401, "Unauthorized", "UNAUTHORIZED", "The Bearer token is invalid or expired.")

    courier_id = claims.get("sub")
    if not isinstance(courier_id, str) or not courier_id.strip():
        return None, _problem(401, "Unauthorized", "UNAUTHORIZED", "The token has no valid subject.")
    if str(claims.get("role", "")).upper() != "COURIER":
        return None, _problem(
            403, "Unauthorized Courier Verification", "UNAUTHORIZED_COURIER",
            "Only couriers may verify handover QR codes.",
        )
    return courier_id, None


def _parse_datetime(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    else:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


@router.post("/{orderId}/verify-qr")
async def verify_delivery_qr(orderId: str, request: Request):
    """Atomically complete a delivery only once for its assigned courier."""
    courier_id, auth_error = _authenticated_courier(request)
    if auth_error is not None:
        return auth_error

    try:
        data = await request.json()
    except ValueError:
        return _problem(400, "Invalid Request", "VALIDATION_ERROR", "The body must contain valid JSON.")

    if not isinstance(data, dict) or not isinstance(data.get("deliveryQrToken"), str) or not data["deliveryQrToken"].strip():
        return _problem(
            400, "Invalid Request", "VALIDATION_ERROR",
            "deliveryQrToken must be a non-empty string.",
        )
    provided_token = data["deliveryQrToken"]

    # Keep verification, redemption and order-status change inside one critical
    # section. Concurrent scans cannot both confirm the same handover.
    with db_lock:
        order = orders_db.get(orderId)
        if order is None:
            return _problem(404, "Order Not Found", "NOT_FOUND", f"Order {orderId} was not found.")

        if order.get("courierId") != courier_id:
            return _problem(
                403, "Unauthorized Courier Verification", "UNAUTHORIZED_COURIER",
                "Only the assigned courier can confirm this delivery.",
            )

        stored_token = order.get("deliveryQrToken")
        if (
            order.get("status") != "IN_DELIVERY"
            or order.get("isRedeemed", False)
            or not isinstance(stored_token, str)
            or not hmac.compare_digest(provided_token, stored_token)
        ):
            return _problem(
                409, "Invalid Delivery Verification", "INVALID_QR_VERIFICATION",
                "The QR token is invalid, already redeemed, or the order cannot be delivered.",
            )

        start = _parse_datetime(order.get("deliveryStart"))
        end = _parse_datetime(order.get("deliveryEnd"))
        now = datetime.now(timezone.utc)
        if start is None or end is None or now < start or now > end:
            return _problem(
                409, "Expired Delivery Window", "EXPIRED_DELIVERY_WINDOW",
                "The scheduled delivery window is not currently active.",
            )

        order["status"] = "DELIVERED"
        order["isRedeemed"] = True
        order["deliveredAt"] = now.isoformat().replace("+00:00", "Z")
        return dict(order)
