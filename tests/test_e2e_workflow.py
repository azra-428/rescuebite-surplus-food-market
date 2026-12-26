"""Final Sprint API end-to-end tests for RescueBite.

These tests create listings and orders through HTTP endpoints instead of
placing completed orders directly in the database. All data is synthetic.
"""

import copy
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from src.db import db_lock, listings_db, orders_db, stores_db
from src.main import app

client = TestClient(app)
TEST_SECRET = "rescuebite-final-e2e-test-only-secret"


def utc_string(value):
    return value.isoformat().replace("+00:00", "Z")


@pytest.fixture(autouse=True)
def isolated_data(monkeypatch):
    """Keep the synthetic E2E scenario independent of other tests."""
    monkeypatch.setenv("RESCUEBITE_JWT_SECRET", TEST_SECRET)
    with db_lock:
        old_stores = copy.deepcopy(stores_db)
        old_listings = copy.deepcopy(listings_db)
        old_orders = copy.deepcopy(orders_db)
        stores_db.clear()
        listings_db.clear()
        orders_db.clear()
    try:
        yield
    finally:
        with db_lock:
            stores_db.clear()
            stores_db.update(old_stores)
            listings_db.clear()
            listings_db.update(old_listings)
            orders_db.clear()
            orders_db.update(old_orders)


def courier_headers(courier="CUR-E2E-01", role="COURIER"):
    token = jwt.encode(
        {
            "sub": courier,
            "role": role,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=15),
        },
        TEST_SECRET,
        algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}


def create_store(approved=True):
    # The current MVP has no store registration endpoint, so the store is a fixture.
    stores_db["STR-E2E"] = {
        "storeId": "STR-E2E",
        "storeName": "E2E Test Bakery",
        "isApproved": approved,
        "latitude": 40.0,
        "longitude": 32.0,
    }


def create_listing(quantity=2, start=None, end=None):
    now = datetime.now(timezone.utc)
    response = client.post(
        "/v1/listings",
        json={
            "storeId": "STR-E2E",
            "title": "E2E Bread and Pastries",
            "category": "BAKERY",
            "description": "Itemized surplus food for integration testing",
            "availableListingQuantity": quantity,
            "estimatedWeightKg": 1.5,
            "originalPrice": 120.0,
            "discountedPrice": 50.0,
            "deliveryStart": utc_string(start or now - timedelta(minutes=5)),
            "deliveryEnd": utc_string(end or now + timedelta(minutes=45)),
            "dietaryPreferences": ["VEGETARIAN"],
            "items": [
                {
                    "itemName": "Sourdough Bread",
                    "quantity": 2,
                    "unit": "loaf",
                    "allergens": ["gluten"],
                }
            ],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


def create_order(listing_id):
    response = client.post(
        "/v1/orders",
        json={"listingId": listing_id, "customerId": "CUST-E2E", "quantity": 1},
    )
    assert response.status_code == 201, response.text
    return response.json()


def mark_ready(order_id):
    for status in ("PREPARING", "READY_FOR_COURIER"):
        response = client.patch(f"/v1/orders/{order_id}/status", json={"status": status})
        assert response.status_code == 200, response.text
        assert response.json()["status"] == status


def claim(order_id, courier="CUR-E2E-01"):
    return client.post(f"/v1/deliveries/{order_id}/claim", json={"courierId": courier})


def verify(order_id, qr_token, *, courier="CUR-E2E-01", role="COURIER"):
    return client.post(
        f"/v1/deliveries/{order_id}/verify-qr",
        json={"deliveryQrToken": qr_token},
        headers=courier_headers(courier, role),
    )


def test_e2e_01_admin_listing_order_delivery_and_metrics():
    """Full HTTP journey: approval -> listing -> order -> courier -> QR -> metrics."""
    create_store(approved=False)

    # An unapproved merchant cannot publish the listing.
    rejected = client.post(
        "/v1/listings",
        json={"storeId": "STR-E2E", "items": [{"itemName": "Bread"}]},
    )
    assert rejected.status_code == 403
    assert rejected.json()["code"] == "STORE_NOT_APPROVED"

    approved = client.patch(
        "/v1/admin/stores/STR-E2E/approve",
        headers={"x-role": "ADMIN"},
        json={"isApproved": True},
    )
    assert approved.status_code == 200
    assert approved.json()["isApproved"] is True

    listing = create_listing(quantity=2)
    result = client.get("/v1/listings", params={"category": "BAKERY"})
    assert result.status_code == 200
    assert any(row["listingId"] == listing["listingId"] for row in result.json())

    order = create_order(listing["listingId"])
    assert order["status"] == "PLACED"
    assert client.get("/v1/metrics/food-waste").json()["totalDeliveredOrders"] == 0
    mark_ready(order["orderId"])

    available = client.get("/v1/deliveries/available")
    assert available.status_code == 200
    assert any(row["orderId"] == order["orderId"] for row in available.json())

    assigned = claim(order["orderId"])
    assert assigned.status_code == 200
    assert assigned.json()["status"] == "IN_DELIVERY"
    assert assigned.json()["courierId"] == "CUR-E2E-01"

    delivered = verify(order["orderId"], order["deliveryQrToken"])
    assert delivered.status_code == 200
    assert delivered.json()["status"] == "DELIVERED"
    assert delivered.json()["isRedeemed"] is True
    assert delivered.json()["deliveredAt"] is not None

    current = client.get(f"/v1/orders/{order['orderId']}")
    assert current.status_code == 200
    assert current.json()["status"] == "DELIVERED"

    metrics = client.get("/v1/metrics/food-waste")
    assert metrics.status_code == 200
    assert metrics.json() == {
        "totalDeliveredOrders": 1,
        "totalRescuedWeightKg": 1.5,
        "co2EmissionsPreventedKg": 3.75,
    }

    repeated = verify(order["orderId"], order["deliveryQrToken"])
    assert repeated.status_code == 409
    assert repeated.json()["code"] == "INVALID_QR_VERIFICATION"
    assert client.get(f"/v1/orders/{order['orderId']}").json()["deliveredAt"] == delivered.json()["deliveredAt"]


def test_e2e_02_final_stock_is_reserved_only_once():
    """Two customer checkouts compete for one real listing created via HTTP."""
    create_store()
    listing = create_listing(quantity=1)
    listing_id = listing["listingId"]

    def checkout(_):
        return client.post("/v1/orders", json={"listingId": listing_id, "quantity": 1})

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(checkout, range(2)))

    assert sorted(response.status_code for response in responses) == [201, 409]
    blocked = next(response for response in responses if response.status_code == 409)
    assert blocked.json()["code"] == "LISTING_SOLD_OUT"
    remaining = client.get(f"/v1/listings/{listing_id}")
    assert remaining.status_code == 200
    assert remaining.json()["availableListingQuantity"] == 0
    assert remaining.json()["status"] == "SOLD_OUT"
    created_orders = [o for o in orders_db.values() if o["listingId"] == listing_id]
    assert len(created_orders) == 1


def test_e2e_03_only_one_courier_can_claim_and_confirm():
    """Two couriers compete; only the assigned one can complete delivery."""
    create_store()
    listing = create_listing(quantity=1)
    order = create_order(listing["listingId"])
    mark_ready(order["orderId"])

    def courier_try(courier_id):
        return claim(order["orderId"], courier_id)

    with ThreadPoolExecutor(max_workers=2) as executor:
        responses = list(executor.map(courier_try, ["CUR-E2E-01", "CUR-E2E-02"]))

    assert sorted(response.status_code for response in responses) == [200, 409]
    assigned = next(response.json()["courierId"] for response in responses if response.status_code == 200)
    rejected = next(response for response in responses if response.status_code == 409)
    assert rejected.json()["code"] == "DELIVERY_ALREADY_CLAIMED"

    wrong_courier = "CUR-E2E-02" if assigned == "CUR-E2E-01" else "CUR-E2E-01"
    wrong = verify(order["orderId"], order["deliveryQrToken"], courier=wrong_courier)
    assert wrong.status_code == 403
    assert wrong.json()["code"] == "UNAUTHORIZED_COURIER"
    assert client.get(f"/v1/orders/{order['orderId']}").json()["status"] == "IN_DELIVERY"

    correct = verify(order["orderId"], order["deliveryQrToken"], courier=assigned)
    assert correct.status_code == 200
    assert correct.json()["status"] == "DELIVERED"
    assert client.get("/v1/metrics/food-waste").json()["totalDeliveredOrders"] == 1


def test_e2e_04_invalid_status_change_keeps_order_unchanged():
    create_store()
    listing = create_listing()
    order = create_order(listing["listingId"])
    rejected = client.patch(
        f"/v1/orders/{order['orderId']}/status",
        json={"status": "READY_FOR_COURIER"},
    )
    assert rejected.status_code == 409
    assert rejected.json()["code"] == "INVALID_STATUS_TRANSITION"
    assert client.get(f"/v1/orders/{order['orderId']}").json()["status"] == "PLACED"


def test_e2e_05_invalid_qr_then_valid_qr():
    create_store()
    listing = create_listing()
    order = create_order(listing["listingId"])
    mark_ready(order["orderId"])
    assert claim(order["orderId"]).status_code == 200

    invalid = verify(order["orderId"], "incorrect-qr-token")
    assert invalid.status_code == 409
    assert invalid.json()["code"] == "INVALID_QR_VERIFICATION"
    assert client.get("/v1/metrics/food-waste").json()["totalDeliveredOrders"] == 0

    correct = verify(order["orderId"], order["deliveryQrToken"])
    assert correct.status_code == 200
    assert correct.json()["status"] == "DELIVERED"


def test_e2e_06_expired_window_blocks_delivery():
    create_store()
    now = datetime.now(timezone.utc)
    listing = create_listing(
        start=now - timedelta(hours=2), end=now - timedelta(hours=1)
    )
    order = create_order(listing["listingId"])
    mark_ready(order["orderId"])
    assert claim(order["orderId"]).status_code == 200

    response = verify(order["orderId"], order["deliveryQrToken"])
    assert response.status_code == 409
    assert response.json()["code"] == "EXPIRED_DELIVERY_WINDOW"
    assert client.get(f"/v1/orders/{order['orderId']}").json()["status"] == "IN_DELIVERY"
    assert client.get("/v1/metrics/food-waste").json()["totalDeliveredOrders"] == 0


def test_e2e_07_customer_cannot_verify_courier_handover():
    create_store()
    listing = create_listing()
    order = create_order(listing["listingId"])
    mark_ready(order["orderId"])
    assert claim(order["orderId"]).status_code == 200

    customer = verify(order["orderId"], order["deliveryQrToken"], role="CUSTOMER")
    assert customer.status_code == 403
    assert customer.json()["code"] == "UNAUTHORIZED_COURIER"
    assert client.get(f"/v1/orders/{order['orderId']}").json()["status"] == "IN_DELIVERY"
