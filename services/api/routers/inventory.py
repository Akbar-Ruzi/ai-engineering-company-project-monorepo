"""Inventory routes: medical supplies, deliveries (inbound) and consumptions (outbound)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from services.api.core.database import get_db
from services.api.core.dependencies import get_current_user
from services.api.inventory import inventory_service
from services.api.inventory.inventory_models import MedicalSupply
from services.api.inventory.inventory_schemas import (
    MedicalSupplyCreate,
    MedicalSupplyRead,
    OrderRead,
    SupplyConsumptionCreate,
    SupplyConsumptionRead,
    SupplyDeliveryCreate,
    SupplyDeliveryRead,
)
from services.api.users.user_models import User

# The login check is on the router, so no inventory route can be left open by mistake.
router = APIRouter(
    prefix="/inventory",
    tags=["inventory"],
    dependencies=[Depends(get_current_user)],
)

DbSession = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_user)]


def _get_supply_or_404(session: Session, supply_id: int) -> MedicalSupply:
    """Return the supply, or stop the request with 404 if the id does not exist."""
    supply = inventory_service.get_supply(session, supply_id)
    if supply is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Supply not found"
        )
    return supply


def _supply_with_stock(supply: MedicalSupply, current_stock: int) -> MedicalSupplyRead:
    """Add the calculated stock to a supply, ready to return."""
    return MedicalSupplyRead(**supply.model_dump(), current_stock=current_stock)


@router.get("/products")
def list_products(session: DbSession) -> list[MedicalSupplyRead]:
    """List every supply with its current stock."""
    # All stock is loaded at once, so the number of queries does not grow with the list.
    stock = inventory_service.get_stock_by_supply(session)
    supplies = inventory_service.list_supplies(session)
    return [
        _supply_with_stock(supply, stock.get(supply.id, 0))
        for supply in supplies
    ]  # fmt: skip


@router.post("/products", status_code=status.HTTP_201_CREATED)
def create_product(data: MedicalSupplyCreate, session: DbSession) -> MedicalSupplyRead:
    """Add a supply. It starts with stock 0. 409 if the sku is already used."""
    try:
        supply = inventory_service.create_supply(session, data)
    except inventory_service.DuplicateSkuError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A supply with sku '{data.sku}' already exists.",
        ) from None
    return _supply_with_stock(supply, current_stock=0)


@router.get("/products/{supply_id}")
def get_product(supply_id: int, session: DbSession) -> MedicalSupplyRead:
    """Return one supply with its current stock. 404 if the id does not exist."""
    supply = _get_supply_or_404(session, supply_id)
    return _supply_with_stock(supply, inventory_service.get_stock(session, supply_id))


@router.get("/orders")
def list_orders(session: DbSession) -> list[OrderRead]:
    """List every delivery and consumption, newest first, each with its supply."""
    return inventory_service.list_orders(session)


@router.post("/orders/inbound", status_code=status.HTTP_201_CREATED)
def create_inbound_order(
    data: SupplyDeliveryCreate, session: DbSession, user: CurrentUser
) -> SupplyDeliveryRead:
    """Record a delivery, which raises the stock. 404 if the supply does not exist."""
    _get_supply_or_404(session, data.supply_id)
    # The user id comes from the login token, never from the request body.
    delivery = inventory_service.create_delivery(session, data, user_uuid=user.id)
    return SupplyDeliveryRead.model_validate(delivery)


@router.post("/orders/outbound", status_code=status.HTTP_201_CREATED)
def create_outbound_order(
    data: SupplyConsumptionCreate, session: DbSession, user: CurrentUser
) -> SupplyConsumptionRead:
    """Record a consumption, which lowers the stock.

    404 if the supply does not exist. 400 if there is not enough stock; nothing is saved.
    """
    supply = _get_supply_or_404(session, data.supply_id)
    try:
        consumption = inventory_service.create_consumption(
            session, supply, data, user_uuid=user.id
        )
    except inventory_service.InsufficientStockError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(error)
        ) from None
    return SupplyConsumptionRead.model_validate(consumption)
