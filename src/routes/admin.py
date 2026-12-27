from typing import Any, Dict, Optional

from fastapi import APIRouter, Body, Header
from fastapi.responses import JSONResponse

from src.db import db_lock, stores_db

router = APIRouter(prefix="/v1/admin", tags=["Admin"])


def _problem(status: int, title: str, code: str, detail: str) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        media_type="application/problem+json",
        content={"title": title, "status": status, "code": code, "detail": detail},
    )

@router.get("/stores")
def list_stores():
    return list(stores_db.values())
@router.patch("/stores/{store_id}/approve")
def approve_store(
    store_id: str,
    payload: Optional[Dict[str, Any]] = Body(default=None),
    x_role: Optional[str] = Header(default=None),
):
    if (x_role or "").upper() != "ADMIN":
        return _problem(403, "Forbidden", "FORBIDDEN", "Admin privileges required.")

    is_approved = True if not payload or "isApproved" not in payload else bool(payload["isApproved"])

    with db_lock:
        store = stores_db.get(store_id)
        if not store:
            return _problem(404, "Store Not Found", "NOT_FOUND", f"Store {store_id} was not found.")

        store["isApproved"] = is_approved
        return dict(store)
