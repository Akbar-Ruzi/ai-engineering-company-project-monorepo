"""Inventory queries: the only inventory file that reads and writes the database.

There are no business rules here. The insert functions send a row to the database but do
not commit it: the service decides when the change becomes permanent.
"""

from sqlmodel import Session, func, select

from services.api.inventory.inventory_models import (
    MedicalSupply,
    SupplyConsumption,
    SupplyDelivery,
)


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


def insert_supply(session: Session, supply: MedicalSupply) -> None:
    """Add a supply. The database raises IntegrityError if the sku is already used."""
    session.add(supply)
    session.flush()


def lock_supply(session: Session, supply: MedicalSupply) -> None:
    """Make other requests that lock this supply wait until this one is finished."""
    session.refresh(supply, with_for_update=True)


def insert_delivery(session: Session, delivery: SupplyDelivery) -> None:
    """Add a delivery."""
    session.add(delivery)
    session.flush()


def insert_consumption(session: Session, consumption: SupplyConsumption) -> None:
    """Add a consumption."""
    session.add(consumption)
    session.flush()


def list_orders_with_supply(
    session: Session,
    order_table: type[SupplyDelivery] | type[SupplyConsumption],
) -> list[tuple[SupplyDelivery | SupplyConsumption, MedicalSupply]]:
    """Every row of one order table, each together with its supply.

    The join loads both in one query. Loading the supply separately for each order would
    make the number of queries grow with the list.
    """
    query = select(order_table, MedicalSupply).join(
        MedicalSupply, order_table.supply_id == MedicalSupply.id
    )
    # return list(session.exec(query).all())
    result = session.exec(query)
    rows = result.all()
    return list(rows)


def total_quantity_by_supply(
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
