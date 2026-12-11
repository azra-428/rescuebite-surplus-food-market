"""US-08 / BR-08: Food Waste Rescue Metrics service."""

from typing import Any, Dict, Iterable

CO2_PER_KG = 2.5


def _get_field(order: Any, key: str, default: Any = None) -> Any:
    if isinstance(order, dict):
        return order.get(key, default)
    return getattr(order, key, default)


def calculate_food_waste_metrics(orders: Iterable[Any]) -> Dict[str, Any]:
    """Aggregate rescued food weight, delivered count, and CO2 strictly from DELIVERED orders."""
    delivered_orders = [
        order for order in (orders or [])
        if _get_field(order, "status") == "DELIVERED"
    ]

    total_delivered_orders = len(delivered_orders)
    total_rescued_weight_kg = round(
        sum(float(_get_field(order, "totalWeightKg", 0) or 0) for order in delivered_orders),
        2,
    )
    co2_emissions_prevented_kg = round(total_rescued_weight_kg * CO2_PER_KG, 2)

    return {
        "totalDeliveredOrders": total_delivered_orders,
        "totalRescuedWeightKg": total_rescued_weight_kg,
        "co2EmissionsPreventedKg": co2_emissions_prevented_kg,
    }
