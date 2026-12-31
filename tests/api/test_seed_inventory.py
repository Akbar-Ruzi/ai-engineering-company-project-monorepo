"""The script that fills an empty inventory with example data."""

import pytest
from sqlmodel import Session, SQLModel, create_engine

from services.api import seed_inventory
from services.api.inventory import inventory_service


@pytest.fixture
def session():
    """An empty inventory in memory. The other API tests share a database with data in it."""
    engine = create_engine("sqlite://")
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_the_example_data_gives_the_expected_stock(session):
    assert seed_inventory.seed(session, "the-owner") is True

    stock = inventory_service.get_stock_by_supply(session)
    supplies = inventory_service.list_supplies(session)
    assert {supply.sku: stock.get(supply.id, 0) for supply in supplies} == {
        "HCR-PPE-001": 120,
        "HCR-PPE-002": 70,
        "HCR-WND-001": 0,
        "HCR-DIAG-001": 25,
        "HCR-DIAG-002": 0,
        "HCR-MED-001": 0,
    }
    orders = inventory_service.list_orders(session)
    assert len(orders) == 7
    assert {order.user_uuid for order in orders} == {"the-owner"}


def test_a_second_run_adds_nothing(session):
    seed_inventory.seed(session, "the-owner")
    assert seed_inventory.seed(session, "the-owner") is False
    assert len(inventory_service.list_supplies(session)) == 6
    assert len(inventory_service.list_orders(session)) == 7


@pytest.mark.parametrize("email", [None, "nobody@example.com"])
def test_an_unknown_owner_stops_the_script(monkeypatch, email):
    monkeypatch.setattr(seed_inventory.settings, "seed_user_email", email)
    with pytest.raises(SystemExit, match="SEED_USER_EMAIL"):
        seed_inventory.main()
