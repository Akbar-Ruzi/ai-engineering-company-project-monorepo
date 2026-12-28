"""Users as stored in TinyDB: the allowed roles and the user record.

A User holds login credentials only. Display name and contact data (name, phone,
address) belong on a separate Profile, never on User.
"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class Role(str, Enum):
    """The only roles a user can have. Any other value is rejected."""

    ADMIN = "admin"
    MANAGER = "manager"
    USER = "user"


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
