"""The supplier directory endpoints."""

import pytest

SUPPLIER = {
    "name": "Test supplier",
    "country": "USA",
    "categories": ["medical_supplies"],
    "monthly_rate": 100,
    "currency": "USD",
    "status": "active",
}


@pytest.fixture
def supplier(client) -> dict:
    response = client.post("/suppliers", json=SUPPLIER)
    assert response.status_code == 201
    return response.json()


def test_create_returns_the_supplier(supplier):
    assert supplier["id"] > 0
    assert supplier["updated_at"]
    assert supplier["name"] == SUPPLIER["name"]


@pytest.mark.parametrize(
    "change",
    [
        {"currency": "GBP"},  # does not match the country
        {"country": "US"},
        {"categories": []},
        {"categories": ["food"]},
        {"monthly_rate": 0},
        {"name": " "},
        {"contract_renewal_date": "2027-02-30"},
    ],
)
def test_create_with_wrong_data_is_422(client, change):
    assert client.post("/suppliers", json=SUPPLIER | change).status_code == 422


def test_get_one(client, supplier):
    response = client.get(f"/suppliers/{supplier['id']}")
    assert response.status_code == 200
    assert response.json() == supplier


def test_filters_must_all_match(client, supplier):
    def ids(**filters) -> list[int]:
        return [found["id"] for found in client.get("/suppliers", params=filters).json()]

    assert supplier["id"] in ids()
    assert supplier["id"] in ids(country="USA", category="medical_supplies")
    assert supplier["id"] not in ids(country="UK")
    assert supplier["id"] not in ids(country="USA", category="training_platforms")
    assert client.get("/suppliers", params={"country": "FR"}).status_code == 422


def test_a_rate_change_renews_updated_at(client, supplier):
    url = f"/suppliers/{supplier['id']}/rate"
    changed = client.patch(url, json={"monthly_rate": 250}).json()
    assert changed["monthly_rate"] == 250
    assert changed["updated_at"] > supplier["updated_at"]


def test_a_status_change_keeps_updated_at(client, supplier):
    url = f"/suppliers/{supplier['id']}/status"
    changed = client.patch(url, json={"status": "suspended"}).json()
    assert changed == supplier | {"status": "suspended"}


def test_delete_only_suspends(client, supplier):
    url = f"/suppliers/{supplier['id']}"
    assert client.delete(url).status_code == 200
    assert client.get(url).json() == supplier | {"status": "suspended"}


def test_unknown_supplier_is_404(client):
    url = "/suppliers/999999"
    assert client.get(url).status_code == 404
    assert client.patch(f"{url}/rate", json={"monthly_rate": 1}).status_code == 404
    assert client.patch(f"{url}/status", json={"status": "active"}).status_code == 404
    assert client.delete(url).status_code == 404
