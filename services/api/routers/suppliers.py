"""Supplier directory endpoints: list, create, update and suspend suppliers."""

from datetime import UTC, datetime

from fastapi import APIRouter, status

from services.api import database
from services.api.models import SupplierCreate, SupplierOut

router = APIRouter(prefix="/suppliers", tags=["suppliers"])


def current_utc_timestamp() -> str:
    """Current UTC time as text, because TinyDB stores plain JSON."""
    return datetime.now(UTC).isoformat()


@router.post("", response_model=SupplierOut, status_code=status.HTTP_201_CREATED)
def create_supplier(supplier: SupplierCreate) -> dict:
    """Add a supplier. The server sets `id` and `updated_at`; values sent by the client are ignored."""
    # mode="json" turns enums and dates into plain text that TinyDB can save.
    data = supplier.model_dump(mode="json")
    data["updated_at"] = current_utc_timestamp()
    return database.insert_supplier(data)
