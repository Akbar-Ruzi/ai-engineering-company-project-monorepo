"""Users: allowed roles and data models.

A User holds login credentials only. Display name and contact data (name, phone,
address) belong on a separate Profile, never on User.
"""

import re
from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field, field_validator

# A simple shape check (something@something.something). The project only needs a
# usable login email, so this avoids adding the extra email-validator package.
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# bcrypt only reads the first 72 bytes of a password and newer versions raise an
# error for longer ones, so longer passwords are rejected up front with a 422.
MAX_PASSWORD_BYTES = 72


class Role(str, Enum):
    """The only roles a user can have. Any other value is rejected."""

    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"


def normalize_email(value: str) -> str:
    """Trim and lowercase the email, so the same address is never stored twice."""
    email = value.strip().lower()
    if not EMAIL_PATTERN.fullmatch(email):
        raise ValueError("email must look like name@example.com")
    return email


class User(BaseModel):
    """A user as stored in the TinyDB `users` table.

    `id` is a UUID string created by the app. It is the user id carried in the
    login token, and other tables store it as `user_uuid`.
    """

    id: str
    email: str
    hashed_password: str
    is_active: bool = True
    role: Role = Role.USER
    created_at: datetime


class UserCreate(BaseModel):
    """Body of POST /users (register).

    There is no `role` field: every new registration gets the `user` role, so
    nobody can sign themselves up as an admin.
    """

    email: str
    password: str = Field(min_length=1)

    @field_validator("email")
    @classmethod
    def email_must_be_valid(cls, value: str) -> str:
        return normalize_email(value)

    @field_validator("password")
    @classmethod
    def password_must_fit_bcrypt(cls, value: str) -> str:
        if len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
            raise ValueError(f"password must be at most {MAX_PASSWORD_BYTES} bytes long")
        return value


class UserRead(BaseModel):
    """A user as returned by the API. Never includes the password hash."""

    id: str
    email: str
    role: Role
    is_active: bool
    created_at: datetime


class Token(BaseModel):
    """Response of POST /auth/login: the signed token and how to send it.

    `token_type` is always "bearer": the client sends the token back in the header
    `Authorization: Bearer <access_token>`.
    """

    access_token: str
    token_type: Literal["bearer"] = "bearer"
