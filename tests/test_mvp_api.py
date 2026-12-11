"""Sprint 3 API integration tests for listings discovery and order lifecycle.

These tests use synthetic in-memory data and restore it after each case.
They cover functionality implemented in the current MVP, not authentication.
"""

import copy

import pytest
from fastapi.testclient import TestClient

from src.db import db_lock, listings_db, orders_db
from src.main import app

client = TestClient(app)


def sample_listing(listing_id, *, category="BAKERY", diet=None,
                   latitude=40.9856, longitude=29.0289,
                   status="AVAILABLE", quantity=3):
    return {
        "listingId": listing_id,
        "title": f"Test surplus {listing_id}",
        "status": status,
        "availableListingQuantity": quantity,
        "category": category,
        "dietaryPreferences": ["VEGETARIAN"] if diet is None else diet,
        "store": {"latitude": latitude, "longitude": longitude},
    }


def sample_order(order_id="ORD-TEST-1", *, status="PLACED"):
    return {"orderId": order_id, "status": status, "notes": None}


@pytest.fixture(autouse=True)
def isolated_mvp_data():
    """Avoid changing orders or listings belonging to other tests."""
    with db_lock:
        original_orders = copy.deepcopy(orders_db)
        original_listings = copy.deepcopy(listings_db)
        orders_db.clear()
        listings_db.clear()
    try:
        yield
    finally:
        with db_lock:
            orders_db.clear()
            orders_db.update(original_orders)
            listings_db.clear()
            listings_db.update(original_listings)


def test_listings_only_returns_available_in_stock_items():
    listings_db.update({
        "A": sample_listing("A"),
        "B": sample_listing("B", status="SOLD_OUT"),
        "C": sample_listing("C", quantity=0),
    })
    response = client.get("/v1/listings")
    assert response.status_code == 200
    assert [item["listingId"] for item in response.json()] == ["A"]


def test_listings_filter_by_category_and_diet():
    listings_db.update({
        "A": sample_listing("A", category="BAKERY", diet=["VEGETARIAN"]),
        "B": sample_listing("B", category="CAFE", diet=["VEGAN"]),
        "C": sample_listing("C", category="BAKERY", diet=["VEGAN"]),
    })
    response = client.get("/v1/listings", params={
        "category": "bakery", "dietaryPreference": "vegan"
    })
    assert response.status_code == 200
    assert [item["listingId"] for item in response.json()] == ["C"]


def test_listings_radius_filters_far_away_stores():
    listings_db.update({
        "NEAR": sample_listing("NEAR", latitude=40.9856, longitude=29.0289),
        "FAR": sample_listing("FAR", latitude=39.9208, longitude=32.8541),
    })
    response = client.get("/v1/listings", params={
        "latitude": 40.9856, "longitude": 29.0289, "radiusKm": 5
    })
    assert response.status_code == 200
    assert [item["listingId"] for item in response.json()] == ["NEAR"]


def test_listings_rejects_incomplete_coordinates():
    response = client.get("/v1/listings", params={"latitude": 40.9856})
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"


@pytest.mark.parametrize("query", [
    {"latitude": 91, "longitude": 29},
    {"latitude": 40, "longitude": 181},
    {"radiusKm": 0},
    {"category": "NOT_A_CATEGORY"},
    {"dietaryPreference": "NOT_A_DIET"},
])
def test_listings_rejects_invalid_filters(query):
    response = client.get("/v1/listings", params=query)
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"


def test_order_details_returns_existing_order():
    orders_db["ORD-TEST-1"] = sample_order()
    response = client.get("/v1/orders/ORD-TEST-1")
    assert response.status_code == 200
    assert response.json()["orderId"] == "ORD-TEST-1"
    assert response.json()["status"] == "PLACED"


def test_order_details_returns_404_for_unknown_order():
    response = client.get("/v1/orders/ORD-MISSING")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


def test_order_status_accepts_valid_lifecycle_transitions():
    orders_db["ORD-TEST-1"] = sample_order()
    preparing = client.patch("/v1/orders/ORD-TEST-1/status", json={"status": "PREPARING"})
    assert preparing.status_code == 200
    assert preparing.json()["status"] == "PREPARING"
    ready = client.patch("/v1/orders/ORD-TEST-1/status", json={"status": "READY_FOR_COURIER"})
    assert ready.status_code == 200
    assert ready.json()["status"] == "READY_FOR_COURIER"
    assert orders_db["ORD-TEST-1"]["status"] == "READY_FOR_COURIER"


def test_order_status_rejects_skipped_transition_without_mutation():
    orders_db["ORD-TEST-1"] = sample_order()
    response = client.patch("/v1/orders/ORD-TEST-1/status", json={"status": "READY_FOR_COURIER"})
    assert response.status_code == 409
    assert response.json()["code"] == "INVALID_STATUS_TRANSITION"
    assert orders_db["ORD-TEST-1"]["status"] == "PLACED"


def test_order_status_rejects_transition_after_delivery():
    orders_db["ORD-TEST-1"] = sample_order(status="DELIVERED")
    response = client.patch("/v1/orders/ORD-TEST-1/status", json={"status": "PREPARING"})
    assert response.status_code == 409
    assert response.json()["code"] == "INVALID_STATUS_TRANSITION"
    assert orders_db["ORD-TEST-1"]["status"] == "DELIVERED"


def test_order_status_rejects_unsupported_status():
    orders_db["ORD-TEST-1"] = sample_order()
    response = client.patch("/v1/orders/ORD-TEST-1/status", json={"status": "CANCELLED"})
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert orders_db["ORD-TEST-1"]["status"] == "PLACED"


def test_order_status_returns_404_for_unknown_order():
    response = client.patch("/v1/orders/ORD-MISSING/status", json={"status": "PREPARING"})
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"
