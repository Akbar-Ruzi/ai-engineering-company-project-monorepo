"""Supplier rules, kept apart from the API routes.

Two rules come from the supplier briefing:
- `updated_at` records when the rate last changed. The server sets it, never the client.
- Suppliers are never removed, only suspended, so an audit can still see which suppliers
  were used in the past.
"""

from services.api.core.utils import current_utc_timestamp
from services.api.suppliers import supplier_repository
from services.api.suppliers.supplier_models import Category, Country, Status
from services.api.suppliers.supplier_schemas import SupplierCreate


def create_supplier(supplier: SupplierCreate) -> dict:
    """Save a new supplier and return it with its id."""
    # mode="json" turns enums and dates into plain text that TinyDB can save.
    data = supplier.model_dump(mode="json")
    data["updated_at"] = current_utc_timestamp()
    return supplier_repository.insert_supplier(data)


def list_suppliers(country: Country | None, category: Category | None) -> list[dict]:
    """All suppliers, suspended ones included, or only those that match the filters."""
    return supplier_repository.list_suppliers(
        country=country.value if country else None,
        category=category.value if category else None,
    )


def get_supplier(supplier_id: int) -> dict | None:
    """One supplier, suspended or not. None if the id does not exist."""
    return supplier_repository.get_supplier(supplier_id)


def change_rate(supplier_id: int, monthly_rate: float) -> dict | None:
    """Change the monthly rate and renew `updated_at`. None if the id does not exist."""
    return supplier_repository.update_supplier(
        supplier_id,
        {"monthly_rate": monthly_rate, "updated_at": current_utc_timestamp()},
    )


def change_status(supplier_id: int, status: Status) -> dict | None:
    """Change the status only; `updated_at` stays the same. None if the id does not exist."""
    return supplier_repository.update_supplier(supplier_id, {"status": status.value})


def suspend_supplier(supplier_id: int) -> dict | None:
    """Suspend a supplier instead of removing it. None if the id does not exist."""
    return change_status(supplier_id, Status.SUSPENDED)
