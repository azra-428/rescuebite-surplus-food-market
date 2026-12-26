from datetime import datetime, timedelta, timezone
from threading import Lock
from typing import Any, Dict

# Atomik stok rezervasyonu (409 Conflict) ve kurye atamasi icin kilit
db_lock = Lock()

stores_db: Dict[str, Dict[str, Any]] = {
    "STR-34-KADIKOY": {
        "storeId": "STR-34-KADIKOY",
        "storeName": "Kadikoy Artisan Bakery",
        "category": "BAKERY",
        "address": "12 Sair Nefi Street, Kadikoy, Istanbul",
        "latitude": 40.9856,
        "longitude": 29.0289,
        "isApproved": True,
    }
}
_now_utc = datetime.now(timezone.utc)
_delivery_start = (_now_utc - timedelta(minutes=10)).strftime("%Y-%m-%dT%H:%M:%SZ")
_delivery_end = (_now_utc + timedelta(hours=4)).strftime("%Y-%m-%dT%H:%M:%SZ")
listings_db: Dict[str, Dict[str, Any]] = {
    "LST-2026-0042": {
        "listingId": "LST-2026-0042",
        "store": stores_db["STR-34-KADIKOY"],
        "title": "Evening Bakery Surplus: 2 Sourdough Loaves & 3 Butter Croissants",
        "category": "BAKERY",
        "description": "Transparent end-of-day surplus listing.",
        "originalPrice": 240.00,
        "discountedPrice": 80.00,
        "deliveryStart": _delivery_start,
        "deliveryEnd": _delivery_end,
        "deliveryStart": "2026-11-02T19:30:00Z",
        "deliveryEnd": "2026-11-02T21:30:00Z",
        "dietaryPreferences": ["VEGETARIAN"],
        "status": "AVAILABLE",
        "availableListingQuantity": 5,
        "items": [
            {
                "itemId": "ITM-01",
                "itemName": "Artisan Sourdough Bread",
                "quantity": 2,
                "unit": "loaf",
                "allergens": ["gluten"],
                "description": "Naturally leavened sourdough bread.",
            }
        ],
    }
}

orders_db: Dict[str, Dict[str, Any]] = {}
