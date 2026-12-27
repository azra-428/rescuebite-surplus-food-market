"""Sprint 3 API integration tests for listings discovery and order lifecycle.

These tests use synthetic in-memory data and restore it after each case.
They cover functionality implemented in the current MVP, not authentication.
"""

import copy

import pytest
from fastapi.testclient import TestClient

from src.db import db_lock, listings_db, orders_db, stores_db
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
        original_stores = copy.deepcopy(stores_db)
        original_orders = copy.deepcopy(orders_db)
        original_listings = copy.deepcopy(listings_db)
        orders_db.clear()
        listings_db.clear()
    try:
        yield
    finally:
        with db_lock:
            stores_db.clear()
            stores_db.update(original_stores)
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


# --- Task 4A Core Transactional API Integration & Concurrency Tests ---


def test_admin_store_approval_enforces_admin_role_and_updates_store():
    stores_db["STR-UNAPPROVED"] = {
        "storeId": "STR-UNAPPROVED",
        "storeName": "Pending Bakery",
        "isApproved": False,
    }
    try:
        forbidden = client.patch("/v1/admin/stores/STR-UNAPPROVED/approve")
        assert forbidden.status_code == 403
        assert forbidden.json()["code"] == "FORBIDDEN"

        missing = client.patch("/v1/admin/stores/STR-NOPE/approve", headers={"x-role": "ADMIN"})
        assert missing.status_code == 404

        approved = client.patch(
            "/v1/admin/stores/STR-UNAPPROVED/approve",
            headers={"x-role": "ADMIN"},
            json={"isApproved": True},
        )
        assert approved.status_code == 200
        assert approved.json()["isApproved"] is True
    finally:
        stores_db.pop("STR-UNAPPROVED", None)


def test_create_listing_enforces_approved_store_and_transparent_items():
    stores_db["STR-PENDING"] = {"storeId": "STR-PENDING", "isApproved": False}
    try:
        unapproved = client.post(
            "/v1/listings",
            json={
                "storeId": "STR-PENDING",
                "title": "Evening Bread",
                "items": [{"itemName": "Sourdough", "quantity": 2, "unit": "loaf", "allergens": ["gluten"]}],
            },
        )
        assert unapproved.status_code == 403
        assert unapproved.json()["code"] == "STORE_NOT_APPROVED"

        empty_items = client.post("/v1/listings", json={"title": "Mystery Bag", "items": []})
        assert empty_items.status_code == 400
        assert empty_items.json()["code"] == "VALIDATION_ERROR"

        created = client.post(
            "/v1/listings",
            json={
                "title": "Artisan Bakery Bundle",
                "category": "BAKERY",
                "availableListingQuantity": 2,
                "estimatedWeightKg": 1.5,
                "discountedPrice": 75.0,
                "items": [{"itemName": "Sourdough", "quantity": 2, "unit": "loaf", "allergens": ["gluten"]}],
            },
        )
        assert created.status_code == 201
        body = created.json()
        assert body["status"] == "AVAILABLE"
        assert body["availableListingQuantity"] == 2
        assert client.get(f"/v1/listings/{body['listingId']}").status_code == 200
    finally:
        stores_db.pop("STR-PENDING", None)


def test_atomic_order_creation_and_concurrent_sold_out_conflict():
    from concurrent.futures import ThreadPoolExecutor

    listings_db["LST-LAST-1"] = sample_listing("LST-LAST-1", quantity=1)

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(
            pool.map(
                lambda _: client.post("/v1/orders", json={"listingId": "LST-LAST-1", "quantity": 1}),
                range(2),
            )
        )

    statuses = sorted(r.status_code for r in responses)
    assert statuses == [201, 409]
    conflict = next(r for r in responses if r.status_code == 409)
    assert conflict.json()["code"] == "LISTING_SOLD_OUT"
    assert listings_db["LST-LAST-1"]["availableListingQuantity"] == 0
    assert listings_db["LST-LAST-1"]["status"] == "SOLD_OUT"


def test_atomic_courier_claim_and_food_waste_metrics_endpoint():
    from concurrent.futures import ThreadPoolExecutor

    listings_db["LST-M1"] = sample_listing("LST-M1", quantity=1)
    listings_db["LST-M1"]["estimatedWeightKg"] = 2.0
    order_res = client.post("/v1/orders", json={"listingId": "LST-M1", "quantity": 1})
    assert order_res.status_code == 201
    order_id = order_res.json()["orderId"]

    assert client.patch(f"/v1/orders/{order_id}/status", json={"status": "PREPARING"}).status_code == 200
    assert client.patch(f"/v1/orders/{order_id}/status", json={"status": "READY_FOR_COURIER"}).status_code == 200

    available = client.get("/v1/deliveries/available")
    assert available.status_code == 200
    assert any(o["orderId"] == order_id for o in available.json())

    with ThreadPoolExecutor(max_workers=2) as pool:
        claims = list(
            pool.map(
                lambda idx: client.post(f"/v1/deliveries/{order_id}/claim", json={"courierId": f"CR-{idx}"}),
                range(2),
            )
        )

    assert sorted(r.status_code for r in claims) == [200, 409]
    conflict = next(r for r in claims if r.status_code == 409)
    assert conflict.json()["code"] == "DELIVERY_ALREADY_CLAIMED"

    orders_db[order_id]["status"] = "DELIVERED"
    metrics = client.get("/v1/metrics/food-waste")
    assert metrics.status_code == 200
    assert metrics.json()["totalDeliveredOrders"] == 1
    assert metrics.json()["totalRescuedWeightKg"] == 2.0
    assert metrics.json()["co2EmissionsPreventedKg"] == 5.0


# --- FIN-09 Panel List Endpoint Tests ---

def test_admin_list_stores_returns_approved_and_pending_stores():
    stores_db.clear()
    stores_db.update({
        "STR-A": {"storeId": "STR-A", "storeName": "Bakery", "isApproved": True},
        "STR-B": {"storeId": "STR-B", "storeName": "Cafe", "isApproved": False},
    })
    response = client.get("/v1/admin/stores")
    assert response.status_code == 200
    assert {store["storeId"]: store for store in response.json()} == stores_db


def test_admin_list_stores_returns_empty_list():
    stores_db.clear()
    response = client.get("/v1/admin/stores")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("query, expected_ids", [
    ({}, {"ORD-A", "ORD-B", "ORD-C"}),
    ({"status": "PLACED"}, {"ORD-A", "ORD-C"}),
    ({"storeId": "STR-A"}, {"ORD-A", "ORD-B"}),
    ({"storeId": "STR-A", "status": "PLACED"}, {"ORD-A"}),
    ({"storeId": "STR-MISSING"}, set()),
    ({"status": "DELIVERED"}, set()),
])
def test_list_orders_filters(query, expected_ids):
    listings_db["LST-A"] = sample_listing("LST-A")
    listings_db["LST-A"]["store"]["storeId"] = "STR-A"
    orders_db.update({
        "ORD-A": {**sample_order("ORD-A"), "storeId": "STR-A"},
        "ORD-B": {**sample_order("ORD-B", status="PREPARING"), "listingId": "LST-A"},
        "ORD-C": {**sample_order("ORD-C"), "storeId": "STR-B"},
    })
    response = client.get("/v1/orders", params=query)
    assert response.status_code == 200
    assert {order["orderId"]: order for order in response.json()} == {
        order_id: orders_db[order_id] for order_id in expected_ids
    }


def test_list_orders_returns_empty_list():
    response = client.get("/v1/orders")
    assert response.status_code == 200
    assert response.json() == []
