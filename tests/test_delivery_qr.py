"""Executable US-07 acceptance tests for POST /v1/deliveries/{orderId}/verify-qr.

All orders and tokens here are synthetic: no production customer data is used.
"""
import copy
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from src.db import db_lock, orders_db
from src.main import app
from src.routes.qr_verification import _parse_datetime

client = TestClient(app)
TEST_SECRET = "for-local-tests-only-a-32-character-minimum-test-signing-key"
ORDER_ID = "ORD-QR-TEST-01"
QR = "test-only-unpredictable-qr-7a2fc8a0b9124bb6"


def utc_string(moment: datetime) -> str:
    return moment.isoformat().replace("+00:00", "Z")


def order_fixture(**changes):
    now = datetime.now(timezone.utc)
    order = {
        "orderId": ORDER_ID,
        "status": "IN_DELIVERY",
        "courierId": "CR-18",
        "deliveryQrToken": QR,
        "deliveryStart": utc_string(now - timedelta(minutes=10)),
        "deliveryEnd": utc_string(now + timedelta(minutes=30)),
        "isRedeemed": False,
        "deliveredAt": None,
    }
    order.update(changes)
    return order


def jwt_headers(*, courier="CR-18", role="COURIER", secret=TEST_SECRET):
    token = jwt.encode(
        {"sub": courier, "role": role, "exp": datetime.now(timezone.utc) + timedelta(minutes=15)},
        secret, algorithm="HS256",
    )
    return {"Authorization": f"Bearer {token}"}


def verify(token=QR, *, headers=None, order_id=ORDER_ID):
    return client.post(
        f"/v1/deliveries/{order_id}/verify-qr",
        headers=jwt_headers() if headers is None else headers,
        json={"deliveryQrToken": token},
    )


@pytest.fixture(autouse=True)
def fresh_order(monkeypatch):
    monkeypatch.setenv("RESCUEBITE_JWT_SECRET", TEST_SECRET)
    with db_lock:
        saved = copy.deepcopy(orders_db)
        orders_db.clear()
        orders_db[ORDER_ID] = order_fixture()
    yield
    with db_lock:
        orders_db.clear()
        orders_db.update(saved)


def test_valid_delivery_marks_delivered_once():
    response = verify()
    assert response.status_code == 200
    assert response.json()["status"] == "DELIVERED"
    assert response.json()["isRedeemed"] is True
    assert response.json()["deliveredAt"] is not None


def test_replayed_token_rejected_without_changing_delivery_time():
    first = verify()
    assert first.status_code == 200
    delivered_at = first.json()["deliveredAt"]
    second = verify()
    assert second.status_code == 409
    assert second.json()["code"] == "INVALID_QR_VERIFICATION"
    assert orders_db[ORDER_ID]["deliveredAt"] == delivered_at


def test_invalid_token_rejected_without_mutating_order():
    response = verify("forged-token")
    assert response.status_code == 409
    assert response.json()["code"] == "INVALID_QR_VERIFICATION"
    assert orders_db[ORDER_ID]["status"] == "IN_DELIVERY"

# Sprint 3, Task 6: additional US-07 QR verification acceptance tests.

def test_expired_delivery_window_rejected():
    now = datetime.now(timezone.utc)
    with db_lock:
        orders_db[ORDER_ID] = order_fixture(
            deliveryStart=utc_string(now - timedelta(hours=2)),
            deliveryEnd=utc_string(now - timedelta(hours=1)),
        )
    response = verify()
    assert response.status_code == 409
    assert response.json()["code"] == "EXPIRED_DELIVERY_WINDOW"
    assert orders_db[ORDER_ID]["status"] == "IN_DELIVERY"
    assert orders_db[ORDER_ID]["isRedeemed"] is False


def test_delivery_before_window_is_rejected():
    now = datetime.now(timezone.utc)
    with db_lock:
        orders_db[ORDER_ID] = order_fixture(
            deliveryStart=utc_string(now + timedelta(hours=1)),
            deliveryEnd=utc_string(now + timedelta(hours=2)),
        )
    response = verify()
    assert response.status_code == 409
    assert response.json()["code"] == "EXPIRED_DELIVERY_WINDOW"
    assert orders_db[ORDER_ID]["status"] == "IN_DELIVERY"


def test_unassigned_courier_cannot_verify_delivery():
    response = verify(headers=jwt_headers(courier="CR-NOT-ASSIGNED"))
    assert response.status_code == 403
    assert response.json()["code"] == "UNAUTHORIZED_COURIER"
    assert orders_db[ORDER_ID]["status"] == "IN_DELIVERY"


def test_non_courier_role_cannot_verify_delivery():
    response = verify(headers=jwt_headers(role="CUSTOMER"))
    assert response.status_code == 403
    assert response.json()["code"] == "UNAUTHORIZED_COURIER"
    assert orders_db[ORDER_ID]["isRedeemed"] is False


def test_missing_authorization_header_is_rejected():
    response = verify(headers={})
    assert response.status_code == 401
    assert response.json()["code"] == "UNAUTHORIZED"
    assert orders_db[ORDER_ID]["status"] == "IN_DELIVERY"


def test_nonexistent_order_returns_404():
    response = verify(order_id="ORD-DOES-NOT-EXIST")
    assert response.status_code == 404
    assert response.json()["code"] == "NOT_FOUND"


def test_empty_qr_token_is_rejected():
    response = verify(token="")
    assert response.status_code == 400
    assert response.json()["code"] == "VALIDATION_ERROR"
    assert orders_db[ORDER_ID]["isRedeemed"] is False


def test_previously_redeemed_qr_is_rejected():
    with db_lock:
        orders_db[ORDER_ID]["isRedeemed"] = True
    response = verify()
    assert response.status_code == 409
    assert response.json()["code"] == "INVALID_QR_VERIFICATION"
    assert orders_db[ORDER_ID]["status"] == "IN_DELIVERY"


def test_invalid_delivery_window_timestamp_is_rejected():
    with db_lock:
        orders_db[ORDER_ID]["deliveryEnd"] = "not-a-date"
    response = verify()
    assert response.status_code == 409
    assert response.json()["code"] == "EXPIRED_DELIVERY_WINDOW"
    assert orders_db[ORDER_ID]["status"] == "IN_DELIVERY"


def test_concurrent_verification_succeeds_only_once():
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: verify().status_code, range(2)))
    assert sorted(results) == [200, 409]
    assert orders_db[ORDER_ID]["status"] == "DELIVERED"
    assert orders_db[ORDER_ID]["isRedeemed"] is True
