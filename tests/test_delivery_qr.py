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
