"""Supplier directory endpoints: list, create, update and suspend suppliers."""

from fastapi import APIRouter, HTTPException, status

from services.api.suppliers import supplier_service
from services.api.suppliers.supplier_models import Category, Country
from services.api.suppliers.supplier_schemas import (
    RateUpdate,
    StatusUpdate,
    SupplierCreate,
    SupplierOut,
)

router = APIRouter(prefix="/suppliers", tags=["suppliers"])


@router.post("", response_model=SupplierOut, status_code=status.HTTP_201_CREATED)
def create_supplier(supplier: SupplierCreate) -> dict:
    """Add a supplier. The server sets `id` and `updated_at`; values sent by the client are ignored."""
    return supplier_service.create_supplier(supplier)


@router.get("", response_model=list[SupplierOut])
def list_suppliers(country: Country | None = None, category: Category | None = None) -> list[dict]:
    """All suppliers, suspended ones included. Optional filters; with both, a supplier must match both.

    Using the enums as parameter types makes FastAPI reject unknown values with 422.
    """
    return supplier_service.list_suppliers(country, category)


@router.get("/{supplier_id}", response_model=SupplierOut)
def get_supplier(supplier_id: int) -> dict:
    """One supplier by id, suspended or not. 404 if the id doesn't exist."""
    supplier = supplier_service.get_supplier(supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return supplier


@router.patch("/{supplier_id}/rate", response_model=SupplierOut)
def update_rate(supplier_id: int, body: RateUpdate) -> dict:
    """Change the monthly rate. `updated_at` is renewed, because it records when the rate last changed."""
    supplier = supplier_service.change_rate(supplier_id, body.monthly_rate)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return supplier


@router.patch("/{supplier_id}/status", response_model=SupplierOut)
def update_status(supplier_id: int, body: StatusUpdate) -> dict:
    """Set the status to active or suspended. `updated_at` stays the same: it only tracks rate changes."""
    supplier = supplier_service.change_status(supplier_id, body.status)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return supplier


@router.delete("/{supplier_id}", response_model=SupplierOut)
def delete_supplier(supplier_id: int) -> dict:
    """Soft delete: suspend the supplier instead of removing it.

    Suppliers are never removed, so an audit can still see which suppliers were used
    in the past. Every other field stays the same, `updated_at` included. Repeating the
    call returns 200 again, and PATCH /suppliers/{id}/status can make the supplier active again.
    """
    supplier = supplier_service.suspend_supplier(supplier_id)
    if supplier is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier not found")
    return supplier
