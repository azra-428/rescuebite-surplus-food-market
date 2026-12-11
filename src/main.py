from fastapi import FastAPI
from src.db import listings_db, orders_db, stores_db
from src.routes import admin, deliveries, listings, metrics, orders, qr_verification

app = FastAPI(
    title="Neighborhood Surplus Food Market API (RescueBite)",
    version="0.2.0",
)

app.include_router(listings.router)
app.include_router(orders.router)
app.include_router(deliveries.router)
app.include_router(qr_verification.router)
app.include_router(admin.router)
app.include_router(metrics.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "stores": len(stores_db),
        "listings": len(listings_db),
        "orders": len(orders_db),
    }
