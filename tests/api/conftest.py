"""Fixtures for the API tests.

These tests only call the API's addresses and never import its internal files (except
the app itself), so they keep working when the code is reorganized.

All tests share one temporary database, so each test creates its own data with unique
values and looks only at that data.
"""

from collections.abc import Callable, Iterator
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from services.api.main import app


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    """The running API. `with` also runs the startup code, which creates the tables."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def account(client: TestClient) -> dict:
    """A registered user: the login form, the user's id, and the headers with the token."""
    form = {"username": f"{uuid4().hex}@example.com", "password": "invented-for-tests"}
    body = {"email": form["username"], "password": form["password"]}
    user = client.post("/users", json=body).json()
    token = client.post("/auth/login", data=form).json()["access_token"]
    return {
        "form": form,
        "id": user["id"],
        "headers": {"Authorization": f"Bearer {token}"},
    }


@pytest.fixture
def new_supply(client: TestClient, account: dict) -> Callable[..., dict]:
    """A function that adds a supply with a unique sku and returns it."""

    def create(**changes) -> dict:
        body = {
            "name": "Test gloves",
            "sku": f"TEST-{uuid4().hex}",
            "category": "ppe",
            "unit": "box",
            "country": "US",
        }
        response = client.post(
            "/inventory/products", json=body | changes, headers=account["headers"]
        )
        assert response.status_code == 201, response.text
        return response.json()

    return create
