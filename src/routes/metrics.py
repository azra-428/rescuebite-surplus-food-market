from fastapi import APIRouter

from src.db import orders_db
from src.services.metrics_service import calculate_food_waste_metrics

router = APIRouter(prefix="/v1/metrics", tags=["Metrics"])


@router.get("/food-waste")
def get_food_waste_metrics():
    return calculate_food_waste_metrics(orders_db.values())
