"""Supplier queries: the only file that reads and writes the `suppliers` table in TinyDB."""

from tinydb import Query
from tinydb.table import Document

from services.api.core.database import db

suppliers = db.table("suppliers")
Supplier = Query()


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
