import uuid
from typing import Any, Dict
from fastapi import APIRouter, HTTPException
from src.db import listings_db

router = APIRouter(prefix="/v1/listings", tags=["Listings"])


@router.get("")
def list_available_listings():
    return list(listings_db.values())


@router.post("", status_code=201)
def create_listing(payload: Dict[str, Any]):
    items = payload.get("items")
    if not isinstance(items, list) or len(items) < 1:
        raise HTTPException(
            status_code=400,
            detail="items must contain at least 1 item (minItems: 1)",
        )

    listing_id = f"LST-2026-{uuid.uuid4().hex[:6].upper()}"
    new_listing = {
        "listingId": listing_id,
        "title": payload.get("title", "Surplus Food Listing"),
        "category": payload.get("category", "BAKERY"),
        "description": payload.get("description", ""),
        "originalPrice": payload.get("originalPrice", 0.0),
        "discountedPrice": payload.get("discountedPrice", 0.0),
        "availableListingQuantity": payload.get("availableListingQuantity", 1),
        "estimatedWeightKg": payload.get("estimatedWeightKg", 1.0),
        "status": "AVAILABLE",
        "items": items,
    }
    listings_db[listing_id] = new_listing
    return new_listing