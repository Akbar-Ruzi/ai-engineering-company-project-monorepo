"""Supplier directory endpoints: list, create, update and suspend suppliers."""

from datetime import UTC, datetime

from fastapi import APIRouter, status

from services.api import database
from services.api.models import Category, Country, SupplierCreate, SupplierOut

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


@router.get("", response_model=list[SupplierOut])
def list_suppliers(country: Country | None = None, category: Category | None = None) -> list[dict]:
    """All suppliers, suspended ones included. Optional filters; with both, a supplier must match both.

    Using the enums as parameter types makes FastAPI reject unknown values with 422.
    """
    return database.list_suppliers(
        country=country.value if country else None,
        category=category.value if category else None,
    )
