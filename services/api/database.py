"""Shared TinyDB storage for the HealthCore API. The only module that talks to TinyDB.

One JSON file holds every table: `suppliers`, `users` (login credentials), and
`profiles` later. Its path comes from TINYDB_PATH; a relative path starts from
the repo root, where the app is run.

Why one file: suppliers and users share a single database client instead of two.
The file is git-ignored because its data changes all the time and holds user data
(emails and password hashes).

Users stay in TinyDB only, also after Supabase is added: other tables refer to a
user by the TinyDB user id, stored as `user_uuid`.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from tinydb import Query, TinyDB
from tinydb.table import Document

load_dotenv()

DEFAULT_DB_PATH = Path(__file__).parent / "data" / "healthcore_db.json"
TINYDB_PATH = Path(os.getenv("TINYDB_PATH") or DEFAULT_DB_PATH)
TINYDB_PATH.parent.mkdir(parents=True, exist_ok=True)

db = TinyDB(TINYDB_PATH, indent=2)
suppliers = db.table("suppliers")
users = db.table("users")

Supplier = Query()
UserRecord = Query()


def _with_id(doc: Document) -> dict:
    """TinyDB keeps the id outside the document: add it as `id`."""
    return {"id": doc.doc_id, **doc}


def insert_supplier(data: dict) -> dict:
    """Store a new supplier and return it with its new id."""
    doc_id = suppliers.insert(data)
    return _with_id(suppliers.get(doc_id=doc_id))


def list_suppliers(country: str | None = None, category: str | None = None) -> list[dict]:
    """All suppliers, or only those matching the given country and/or category (AND)."""
    condition = None
    if country:
        condition = Supplier.country == country
    if category:
        has_category = Supplier.categories.any([category])
        condition = has_category if condition is None else condition & has_category
    docs = suppliers.all() if condition is None else suppliers.search(condition)
    return [_with_id(doc) for doc in docs]


def get_supplier(supplier_id: int) -> dict | None:
    """One supplier by id, or None if it doesn't exist."""
    doc = suppliers.get(doc_id=supplier_id)
    return _with_id(doc) if doc else None


def update_supplier(supplier_id: int, fields: dict) -> dict | None:
    """Change some fields and return the updated supplier, or None if it doesn't exist.

    There is no delete helper on purpose: suppliers are never removed, only suspended,
    so an audit can still see which suppliers were used in the past.
    """
    if not suppliers.contains(doc_id=supplier_id):
        return None
    suppliers.update(fields, doc_ids=[supplier_id])
    return get_supplier(supplier_id)


def supplier_exists(name: str, country: str) -> bool:
    """True if a supplier with this name and country is already stored (seeder duplicate check)."""
    return suppliers.contains((Supplier.name == name) & (Supplier.country == country))


# Users keep their own UUID in the `id` field, because other tables store it as
# `user_uuid`. So these helpers don't use _with_id, which would replace it with
# TinyDB's internal number.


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
