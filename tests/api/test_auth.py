"""Register, log in, and the token check."""

import os
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from jose import jwt


def make_token(user_id: str, *, minutes: int, key: str | None = None) -> dict:
    """Headers with a token made by the test, to try tokens that the API never gives out."""
    claims = {"sub": user_id, "exp": datetime.now(UTC) + timedelta(minutes=minutes)}
    token = jwt.encode(claims, key or os.environ["JWT_SECRET"], algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}


def test_register_returns_the_user_without_the_password(client):
    email = f"{uuid4().hex}@example.com"
    # The API must ignore the role: nobody can register as an admin.
    body = {"email": email, "password": "invented-for-tests", "role": "admin"}
    response = client.post("/users", json=body)
    assert response.status_code == 201
    user = response.json()
    assert user["email"] == email
    assert user["role"] == "user"
    assert set(user) == {"id", "email", "role", "is_active", "created_at"}


def test_register_with_a_used_email_is_409(client, account):
    # Capital letters must not make it a different email.
    email = account["form"]["username"].upper()
    response = client.post("/users", json={"email": email, "password": "another-one"})
    assert response.status_code == 409


@pytest.mark.parametrize(
    "body",
    [
        {"email": "not-an-email", "password": "invented-for-tests"},
        {"email": "someone@example.com", "password": ""},
        {"email": "someone@example.com", "password": "x" * 73},
    ],
)
def test_register_with_wrong_data_is_422(client, body):
    assert client.post("/users", json=body).status_code == 422


def test_login_gives_a_token_that_works(client, account):
    response = client.post("/auth/login", data=account["form"])
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    headers = {"Authorization": f"Bearer {response.json()['access_token']}"}
    me = client.get("/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["id"] == account["id"]
    assert "hashed_password" not in me.json()


def test_wrong_password_and_unknown_email_give_the_same_answer(client, account):
    wrong = client.post("/auth/login", data=account["form"] | {"password": "wrong"})
    unknown = client.post(
        "/auth/login", data=account["form"] | {"username": "nobody@example.com"}
    )
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_no_token_is_401(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_a_token_made_by_the_test_works_when_it_is_valid(client, account):
    """Proves that the bad tokens below fail for the right reason."""
    headers = make_token(account["id"], minutes=5)
    assert client.get("/auth/me", headers=headers).status_code == 200


def test_bad_tokens_are_401_with_the_same_answer(client, account):
    bad_headers = [
        {"Authorization": "Bearer not-a-token"},
        make_token(account["id"], minutes=-5),  # expired
        make_token(account["id"], minutes=5, key="another-key" * 4),  # forged
        make_token("unknown-user", minutes=5),
    ]
    for headers in bad_headers:
        response = client.get("/auth/me", headers=headers)
        assert response.status_code == 401
        assert response.json()["detail"] == "Could not validate credentials"
