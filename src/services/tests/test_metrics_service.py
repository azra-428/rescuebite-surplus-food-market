from src.services.metrics_service import calculate_food_waste_metrics


def test_tc_unit_08_aggregates_only_delivered_orders():
    orders = [
        {"id": "ORD-1", "status": "DELIVERED", "totalWeightKg": 1.5},
        {"id": "ORD-2", "status": "CANCELLED", "totalWeightKg": 2.0},
        {"id": "ORD-3", "status": "IN_DELIVERY", "totalWeightKg": 1.0},
        {"id": "ORD-4", "status": "DELIVERED", "totalWeightKg": 2.5},
    ]

    result = calculate_food_waste_metrics(orders)

    assert result == {
        "totalDeliveredOrders": 2,
        "totalRescuedWeightKg": 4.0,
        "co2EmissionsPreventedKg": 10.0,
    }


def test_returns_zeros_when_no_orders_are_delivered():
    orders = [
        {"id": "ORD-5", "status": "PLACED", "totalWeightKg": 3.0},
        {"id": "ORD-6", "status": "CANCELLED", "totalWeightKg": 1.2},
    ]

    assert calculate_food_waste_metrics(orders) == {
        "totalDeliveredOrders": 0,
        "totalRescuedWeightKg": 0.0,
        "co2EmissionsPreventedKg": 0.0,
    }
