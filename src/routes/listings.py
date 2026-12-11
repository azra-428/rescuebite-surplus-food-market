from fastapi import APIRouter
from src.db import listings_db

router = APIRouter(prefix="/v1/listings", tags=["Listings"])


@router.get("")
def list_available_listings():
    return list(listings_db.values())