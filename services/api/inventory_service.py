"""Inventory rules: supplies, deliveries, and calculating stock (the only place that does).

Stock = everything delivered minus everything consumed. It is counted per supply for the
whole company, not per clinic.
"""

from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, func, select

from services.api.inventory_models import (
    MedicalSupply,
    SupplyConsumption,
    SupplyDelivery,
)
from services.api.inventory_schemas import MedicalSupplyCreate, SupplyDeliveryCreate


class DuplicateSkuError(Exception):
    """Another supply already uses this sku."""


def list_supplies(session: Session) -> list[MedicalSupply]:
    """Every supply, oldest first."""

    # return list(session.exec(select(MedicalSupply).order_by(MedicalSupply.id)).all())
    query = select(MedicalSupply)
    query = query.order_by(MedicalSupply.id)
    result = session.exec(query)
    supplies = result.all()
    return list(supplies)


def get_supply(session: Session, supply_id: int) -> MedicalSupply | None:
    """One supply, or None if the id does not exist."""
    return session.get(MedicalSupply, supply_id)


def create_supply(session: Session, data: MedicalSupplyCreate) -> MedicalSupply:
    """Save a new supply. Raises DuplicateSkuError if the sku is already used."""
    # mode="json" turns the enums into plain text for the database.
    supply = MedicalSupply(**data.model_dump(mode="json"))
    session.add(supply)
    try:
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
    session.add(delivery)
    session.commit()
    session.refresh(delivery)
    return delivery


def _total_quantity_by_supply(
    session: Session,
    order_table: type[SupplyDelivery] | type[SupplyConsumption],
    supply_id: int | None,
) -> dict[int, int]:
    """Add up the quantities in one order table, as {supply_id: total}."""
    query = select(order_table.supply_id, func.sum(order_table.quantity)).group_by(
        order_table.supply_id
    )
    if supply_id is not None:
        query = query.where(order_table.supply_id == supply_id)
    return dict(session.exec(query).all())


def get_stock_by_supply(
    session: Session, supply_id: int | None = None
) -> dict[int, int]:
    """Current stock as {supply_id: stock}, for every supply or only the given one.

    A supply with no orders is not in the result: read it with `.get(supply_id, 0)`.

    Deliveries and consumptions are added up in two separate queries. Joining both tables
    in one query would repeat rows and count the same quantity more than once.
    """
    delivered = _total_quantity_by_supply(session, SupplyDelivery, supply_id)
    consumed = _total_quantity_by_supply(session, SupplyConsumption, supply_id)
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
