from fastapi import APIRouter, Header, HTTPException
from src.db import stores_db

router = APIRouter(prefix="/v1/admin", tags=["Admin"])


@router.patch("/stores/{store_id}/approve")
def approve_store(store_id: str, x_role: str | None = Header(default=None)):
    if x_role != "ADMIN":
        raise HTTPException(status_code=403, detail="Admin privileges required")

    store = stores_db.get(store_id)
    if not store:
        raise HTTPException(status_code=404, detail="Store not found")

    store["isApproved"] = True
    return store