"""User queries: the only file that reads and writes the `users` table in TinyDB.

Users keep their own UUID in the `id` field, because other tables store it as
`user_uuid`. TinyDB's internal number is never used as the user id.
"""

from tinydb import Query

from services.api.core.database import db

users = db.table("users")
UserRecord = Query()


def insert_user(data: dict) -> dict:
    """Store a new user record (it already contains its `id`) and return it."""
    users.insert(data)
    return data


def find_user_by_email(email: str) -> dict | None:
    """One user by email (already lowercased by the caller), or None."""
    return users.get(UserRecord.email == email)


def find_user_by_id(user_id: str) -> dict | None:
    """One user by its UUID, or None."""
    return users.get(UserRecord.id == user_id)
