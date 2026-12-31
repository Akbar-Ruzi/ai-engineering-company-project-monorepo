"""Inventory rules: supplies, deliveries, consumptions, and calculating stock.

Stock = everything delivered minus everything consumed. It is counted per supply for the
whole company, not per clinic.

The database queries are in inventory_repository.py. The functions here decide when a
change is saved for good (`commit`).
"""

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

from services.api.inventory import inventory_repository
from services.api.inventory.inventory_models import (
    MedicalSupply,
    SupplyConsumption,
    SupplyDelivery,
)
from services.api.inventory.inventory_schemas import (
    MedicalSupplyCreate,
    SupplyConsumptionCreate,
    SupplyDeliveryCreate,
)


class DuplicateSkuError(Exception):
    """Another supply already uses this sku."""


class InsufficientStockError(Exception):
    """A consumption asks for more than there is. Its message is shown to the client."""

    def __init__(self, name: str, available: int, quantity: int) -> None:
        # The project instructions require exactly this text.
        super().__init__(
            f"Insufficient stock for supply '{name}'. "
            f"Available: {available}, requested: {quantity}."
        )


def list_supplies(session: Session) -> list[MedicalSupply]:
    """Every supply, oldest first."""
    return inventory_repository.list_supplies(session)


def get_supply(session: Session, supply_id: int) -> MedicalSupply | None:
    """One supply, or None if the id does not exist."""
    return inventory_repository.get_supply(session, supply_id)


def create_supply(session: Session, data: MedicalSupplyCreate) -> MedicalSupply:
    """Save a new supply. Raises DuplicateSkuError if the sku is already used."""
    # mode="json" turns the enums into plain text for the database.
    supply = MedicalSupply(**data.model_dump(mode="json"))
    try:
        inventory_repository.insert_supply(session, supply)
        session.commit()
    except IntegrityError as error:
        # The database checks the sku, so two requests at the same moment cannot both save it.
        session.rollback()
        raise DuplicateSkuError(data.sku) from error
    session.refresh(supply)
    return supply


def create_delivery(
    session: Session, data: SupplyDeliveryCreate, user_uuid: str
) -> SupplyDelivery:
    """Save a delivery, with the user who recorded it. The supply must exist."""
    delivery = SupplyDelivery(**data.model_dump(mode="json"), user_uuid=user_uuid)
    inventory_repository.insert_delivery(session, delivery)
    session.commit()
    session.refresh(delivery)
    return delivery


def create_consumption(
    session: Session,
    supply: MedicalSupply,
    data: SupplyConsumptionCreate,
    user_uuid: str,
) -> SupplyConsumption:
    """Save a consumption, with the user who recorded it.

    Raises InsufficientStockError, and saves nothing, if there is not enough stock.
    """
    # Without the lock, two requests at the same moment could both see the last boxes
    # and both take them. The lock ends when this request commits or fails.
    inventory_repository.lock_supply(session, supply)
    available = get_stock(session, supply.id)
    if data.quantity > available:
        raise InsufficientStockError(supply.name, available, data.quantity)

    consumption = SupplyConsumption(**data.model_dump(mode="json"), user_uuid=user_uuid)
    inventory_repository.insert_consumption(session, consumption)
    session.commit()
    session.refresh(consumption)
    return consumption


def get_stock_by_supply(
    session: Session, supply_id: int | None = None
) -> dict[int, int]:
    """Current stock as {supply_id: stock}, for every supply or only the given one.

    A supply with no orders is not in the result: read it with `.get(supply_id, 0)`.

    Deliveries and consumptions are added up in two separate queries. Joining both tables
    in one query would repeat rows and count the same quantity more than once.
    """
    delivered = inventory_repository.total_quantity_by_supply(
        session, SupplyDelivery, supply_id
    )
    consumed = inventory_repository.total_quantity_by_supply(
        session, SupplyConsumption, supply_id
    )
    # return {
    #     id_: delivered.get(id_, 0) - consumed.get(id_, 0)
    #     for id_ in delivered.keys() | consumed.keys()
    # }
    all_supply_ids = delivered.keys() | consumed.keys()

    stock = {}

    for id_ in all_supply_ids:
        total_delivered = delivered.get(id_, 0)

        total_consumed = consumed.get(id_, 0)

        current_stock = total_delivered - total_consumed

        stock[id_] = current_stock

    return stock


def get_stock(session: Session, supply_id: int) -> int:
    """Current stock of one supply. A supply with no orders has 0."""
    return get_stock_by_supply(session, supply_id).get(supply_id, 0)
