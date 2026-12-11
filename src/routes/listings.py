from math import asin, cos, radians, sin, sqrt
from typing import Optional

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from src.db import listings_db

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
