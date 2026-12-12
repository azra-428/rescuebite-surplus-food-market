from math import asin, cos, radians, sin, sqrt
from typing import Any, Dict, Optional
import uuid

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from src.db import db_lock, listings_db, stores_db

router = APIRouter(prefix="/v1/listings", tags=["Listings"])

SUPPORTED_CATEGORIES = {"BAKERY", "MEALS", "GROCERY", "CAFE", "ALL"}
SUPPORTED_DIETARY_PREFERENCES = {
    "ALL", "VEGAN", "VEGETARIAN", "GLUTEN_FREE", "HALAL", "DAIRY_FREE"
}


def _problem(status: int, title: str, code: str, detail: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={"title": title, "status": status, "code": code, "detail": detail},
    )


def _distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return great-circle distance between two coordinates using the Haversine formula."""
    earth_radius_km = 6371.0
    lat_delta = radians(lat2 - lat1)
    lon_delta = radians(lon2 - lon1)
    value = sin(lat_delta / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(lon_delta / 2) ** 2
    return earth_radius_km * 2 * asin(sqrt(value))


@router.get("")
def list_available_listings(
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    radiusKm: float = 5,
    category: str = "ALL",
    dietaryPreference: str = "ALL",
):
    """List available surplus food, optionally filtered by location, category and diet."""
    if (latitude is None) != (longitude is None):
        return _problem(400, "Invalid Location Filter", "VALIDATION_ERROR", "latitude and longitude must be supplied together.")
    if latitude is not None and not -90 <= latitude <= 90:
        return _problem(400, "Invalid Latitude", "VALIDATION_ERROR", "latitude must be between -90 and 90.")
    if longitude is not None and not -180 <= longitude <= 180:
        return _problem(400, "Invalid Longitude", "VALIDATION_ERROR", "longitude must be between -180 and 180.")
    if radiusKm <= 0:
        return _problem(400, "Invalid Radius", "VALIDATION_ERROR", "radiusKm must be greater than zero.")

    category = category.upper()
    dietary_preference = dietaryPreference.upper()
    if category not in SUPPORTED_CATEGORIES:
        return _problem(400, "Invalid Category", "VALIDATION_ERROR", "category is not supported.")
    if dietary_preference not in SUPPORTED_DIETARY_PREFERENCES:
        return _problem(400, "Invalid Dietary Preference", "VALIDATION_ERROR", "dietaryPreference is not supported.")

    results = []
    for listing in listings_db.values():
        if listing.get("status") != "AVAILABLE" or listing.get("availableListingQuantity", 0) <= 0:
            continue
        if category != "ALL" and listing.get("category", "").upper() != category:
            continue
        if dietary_preference != "ALL" and dietary_preference not in {p.upper() for p in listing.get("dietaryPreferences", [])}:
            continue
        if latitude is not None and longitude is not None:
            store = listing.get("store", {})
            store_lat = store.get("latitude")
            store_lon = store.get("longitude")
            if store_lat is None or store_lon is None or _distance_km(latitude, longitude, store_lat, store_lon) > radiusKm:
                continue
        results.append(listing)
    return results


@router.get("/{listingId}")
def get_listing_details(listingId: str):
    """Return complete transparent listing details."""
    listing = listings_db.get(listingId)
    if listing is None:
        return _problem(404, "Listing Not Found", "NOT_FOUND", f"Listing {listingId} was not found.")
    return dict(listing)


@router.post("", status_code=201)
def create_listing(payload: Dict[str, Any]):
    """Create a transparent itemized surplus food listing (no mystery boxes)."""
    store_id = payload.get("storeId")
    store = None
    if store_id is not None:
        store = stores_db.get(store_id)
        if store is None:
            return _problem(404, "Store Not Found", "NOT_FOUND", f"Store {store_id} was not found.")
        if not store.get("isApproved", False):
            return _problem(
                403,
                "Store Not Approved",
                "STORE_NOT_APPROVED",
                "Merchant account must be approved by an administrator before creating surplus food listings.",
            )

    items = payload.get("items")
    if not isinstance(items, list) or len(items) < 1:
        return _problem(
            400,
            "Invalid Listing Items",
            "VALIDATION_ERROR",
            "items must contain at least 1 itemized food entry (minItems: 1).",
        )

    quantity = int(payload.get("availableListingQuantity", payload.get("initialListingQuantity", 1)))
    if quantity < 1:
        return _problem(400, "Invalid Quantity", "VALIDATION_ERROR", "availableListingQuantity must be at least 1.")

    listing_id = f"LST-2026-{uuid.uuid4().hex[:6].upper()}"
    default_store = store or next(iter(stores_db.values()), {"storeId": "STR-DEFAULT", "isApproved": True})
    new_listing = {
        "listingId": listing_id,
        "store": default_store,
        "title": payload.get("title", "Surplus Food Listing"),
        "category": str(payload.get("category", "BAKERY")).upper(),
        "description": payload.get("description", ""),
        "originalPrice": float(payload.get("originalPrice", 0.0)),
        "discountedPrice": float(payload.get("discountedPrice", 0.0)),
        "availableListingQuantity": quantity,
        "estimatedWeightKg": float(payload.get("estimatedWeightKg", 1.0)),
        "deliveryStart": payload.get("deliveryStart"),
        "deliveryEnd": payload.get("deliveryEnd"),
        "dietaryPreferences": payload.get("dietaryPreferences", []),
        "status": "AVAILABLE",
        "items": items,
    }
    with db_lock:
        listings_db[listing_id] = new_listing
    return new_listing
