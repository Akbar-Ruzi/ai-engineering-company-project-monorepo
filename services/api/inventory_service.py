"""Inventory rules. The only place where stock is calculated.

Stock = everything delivered minus everything consumed. It is counted per supply for the
whole company, not per clinic.
"""

from sqlmodel import Session, func, select

from services.api.inventory_models import SupplyConsumption, SupplyDelivery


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


def get_stock_by_supply(session: Session, supply_id: int | None = None) -> dict[int, int]:
    """Current stock as {supply_id: stock}, for every supply or only the given one.

    A supply with no orders is not in the result: read it with `.get(supply_id, 0)`.

    Deliveries and consumptions are added up in two separate queries. Joining both tables
    in one query would repeat rows and count the same quantity more than once.
    """
    delivered = _total_quantity_by_supply(session, SupplyDelivery, supply_id)
    consumed = _total_quantity_by_supply(session, SupplyConsumption, supply_id)
    return {
        id_: delivered.get(id_, 0) - consumed.get(id_, 0) for id_ in delivered.keys() | consumed.keys()
    }


def get_stock(session: Session, supply_id: int) -> int:
    """Current stock of one supply. A supply with no orders has 0."""
    return get_stock_by_supply(session, supply_id).get(supply_id, 0)
