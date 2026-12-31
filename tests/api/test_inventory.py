"""The inventory endpoints: products, deliveries, consumptions and the order list."""

import pytest

PRODUCTS = "/inventory/products"
ORDERS = "/inventory/orders"
INBOUND = "/inventory/orders/inbound"
OUTBOUND = "/inventory/orders/outbound"


def delivery(supply_id: int, **changes) -> dict:
    body = {
        "supply_id": supply_id,
        "quantity": 20,
        "vendor_name": "Test vendor",
        "clinic_id": 1,
    }
    return body | changes


def consumption(supply_id: int, **changes) -> dict:
    body = {
        "supply_id": supply_id,
        "quantity": 5,
        "consumption_type": "clinical_use",
        "clinic_id": 1,
    }
    return body | changes


@pytest.fixture
def supply_with_20(client, account, new_supply) -> dict:
    """A supply with 20 in stock."""
    supply = new_supply()
    body = delivery(supply["id"], quantity=20)
    assert client.post(INBOUND, json=body, headers=account["headers"]).status_code == 201
    return supply


def stock_of(client, account, supply: dict) -> int:
    url = f"{PRODUCTS}/{supply['id']}"
    return client.get(url, headers=account["headers"]).json()["current_stock"]


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", PRODUCTS),
        ("POST", PRODUCTS),
        ("GET", f"{PRODUCTS}/1"),
        ("GET", ORDERS),
        ("POST", INBOUND),
        ("POST", OUTBOUND),
    ],
)
def test_every_endpoint_needs_a_login(client, method, path):
    assert client.request(method, path).status_code == 401


def test_a_new_supply_has_no_stock(client, account, new_supply):
    supply = new_supply(current_stock=99)  # a stock sent by the client is ignored
    assert supply["current_stock"] == 0
    assert supply["country"] == "US"
    response = client.get(f"{PRODUCTS}/{supply['id']}", headers=account["headers"])
    assert response.status_code == 200
    assert response.json() == supply


def test_a_used_sku_is_409(client, account, new_supply):
    supply = new_supply()
    response = client.post(PRODUCTS, json=supply, headers=account["headers"])
    assert response.status_code == 409
    assert supply["sku"] in response.json()["detail"]


@pytest.mark.parametrize(
    "change",
    [{"category": "food"}, {"unit": "kg"}, {"country": "FR"}, {"name": " "}, {"sku": ""}],
)
def test_a_supply_with_wrong_data_is_422(client, account, change):
    body = {
        "name": "Test gloves",
        "sku": "TEST-WRONG",
        "category": "ppe",
        "unit": "box",
        "country": "US",
    }
    response = client.post(PRODUCTS, json=body | change, headers=account["headers"])
    assert response.status_code == 422


def test_unknown_supply_is_404(client, account):
    headers = account["headers"]
    assert client.get(f"{PRODUCTS}/999999", headers=headers).status_code == 404
    response = client.post(INBOUND, json=delivery(999999), headers=headers)
    assert response.status_code == 404


def test_deliveries_raise_the_stock_of_their_supply_only(client, account, new_supply):
    headers = account["headers"]
    delivered, other = new_supply(), new_supply()
    for quantity in (20, 5):
        body = delivery(delivered["id"], quantity=quantity)
        assert client.post(INBOUND, json=body, headers=headers).status_code == 201

    one = client.get(f"{PRODUCTS}/{delivered['id']}", headers=headers).json()
    assert one["current_stock"] == 25
    products = client.get(PRODUCTS, headers=headers).json()
    stock = {product["id"]: product["current_stock"] for product in products}
    assert stock[delivered["id"]] == 25
    assert stock[other["id"]] == 0


def test_a_delivery_stores_the_logged_in_user(client, account, new_supply):
    body = delivery(new_supply()["id"], user_uuid="someone-else")
    response = client.post(INBOUND, json=body, headers=account["headers"])
    assert response.status_code == 201
    assert response.json()["user_uuid"] == account["id"]
    assert response.json()["created_at"]


@pytest.mark.parametrize(
    "change",
    [
        {"quantity": 0},
        {"quantity": -5},
        {"clinic_id": 0},
        {"clinic_id": 13},
        {"vendor_name": " "},
    ],
)
def test_a_delivery_with_wrong_data_is_422(client, account, new_supply, change):
    supply_id = new_supply()["id"]
    body = delivery(supply_id, **change)
    response = client.post(INBOUND, json=body, headers=account["headers"])
    assert response.status_code == 422
    supply = client.get(f"{PRODUCTS}/{supply_id}", headers=account["headers"]).json()
    assert supply["current_stock"] == 0


@pytest.mark.parametrize("method", ["PUT", "PATCH", "DELETE"])
def test_a_supply_cannot_be_edited(client, account, new_supply, method):
    url = f"{PRODUCTS}/{new_supply()['id']}"
    assert client.request(method, url, headers=account["headers"]).status_code == 405


@pytest.mark.parametrize("consumption_type", ["clinical_use", "expiry_waste"])
def test_a_consumption_lowers_the_stock(client, account, supply_with_20, consumption_type):
    body = consumption(
        supply_with_20["id"],
        consumption_type=consumption_type,
        clinic_id=12,  # stock is shared: the delivery was for clinic 1
        user_uuid="someone-else",
    )
    response = client.post(OUTBOUND, json=body, headers=account["headers"])
    assert response.status_code == 201
    assert response.json()["consumption_type"] == consumption_type
    assert response.json()["user_uuid"] == account["id"]
    assert stock_of(client, account, supply_with_20) == 15


def test_too_much_is_400_and_saves_nothing(client, account, supply_with_20):
    body = consumption(supply_with_20["id"], quantity=21)
    response = client.post(OUTBOUND, json=body, headers=account["headers"])
    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Insufficient stock for supply 'Test gloves'. Available: 20, requested: 21."
    )
    assert stock_of(client, account, supply_with_20) == 20


def test_all_the_stock_can_be_used_but_no_more(client, account, supply_with_20):
    headers = account["headers"]
    body = consumption(supply_with_20["id"], quantity=20)
    assert client.post(OUTBOUND, json=body, headers=headers).status_code == 201
    assert stock_of(client, account, supply_with_20) == 0
    body = consumption(supply_with_20["id"], quantity=1)
    assert client.post(OUTBOUND, json=body, headers=headers).status_code == 400


def test_a_consumption_of_an_unknown_supply_is_404(client, account):
    body = consumption(999999)
    response = client.post(OUTBOUND, json=body, headers=account["headers"])
    assert response.status_code == 404


@pytest.mark.parametrize(
    "change",
    [
        {"consumption_type": "lost"},
        {"quantity": 0},
        {"quantity": -5},
        {"clinic_id": 0},
        {"clinic_id": 13},
    ],
)
def test_a_consumption_with_wrong_data_is_422(client, account, supply_with_20, change):
    body = consumption(supply_with_20["id"], **change)
    response = client.post(OUTBOUND, json=body, headers=account["headers"])
    assert response.status_code == 422
    assert stock_of(client, account, supply_with_20) == 20


def test_the_order_list_has_both_types_with_their_supply(client, account, supply_with_20):
    headers = account["headers"]
    body = consumption(supply_with_20["id"])
    saved = client.post(OUTBOUND, json=body, headers=headers).json()

    response = client.get(ORDERS, headers=headers)
    assert response.status_code == 200
    # Other tests save orders too, so look only at the orders of this supply.
    orders = [o for o in response.json() if o["supply_id"] == supply_with_20["id"]]
    assert [o["order_type"] for o in orders] == ["outbound", "inbound"]  # newest first

    outbound, inbound = orders
    assert outbound["id"] == saved["id"]
    assert (outbound["quantity"], inbound["quantity"]) == (5, 20)
    assert outbound["consumption_type"] == "clinical_use"
    assert outbound["vendor_name"] is None
    assert inbound["vendor_name"] == "Test vendor"
    assert inbound["consumption_type"] is None

    supply = {k: v for k, v in supply_with_20.items() if k != "current_stock"}
    for order in orders:
        assert order["supply"] == supply
        assert order["user_uuid"] == account["id"]
