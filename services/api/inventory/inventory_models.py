"""The three inventory tables in Supabase.

The stock of a supply is never stored here. It is always calculated as the sum of its
deliveries minus the sum of its consumptions, so it can never disagree with them.

`user_uuid` is the TinyDB user id from the login token. It is plain text, not a foreign
key, because users are not stored in Supabase. `clinic_id` (1 to 12) is a plain number
for the same reason: there is no clinics table.

Allowed values (categories, units, countries, ...) are checked by the request schemas,
because SQLModel does not validate classes that are tables.
"""

from datetime import UTC, datetime

from sqlmodel import DateTime, Field, SQLModel


def _utc_now() -> datetime:
    return datetime.now(UTC)


class MedicalSupply(SQLModel, table=True):
    """A medical product that the clinics use."""

    id: int | None = Field(default=None, primary_key=True)
    name: str
    sku: str = Field(unique=True, index=True)
    category: str
    unit: str
    country: str


class SupplyDelivery(SQLModel, table=True):
    """Stock that arrived from a vendor (inbound)."""

    id: int | None = Field(default=None, primary_key=True)
    supply_id: int = Field(foreign_key="medicalsupply.id", index=True)
    quantity: int
    vendor_name: str
    clinic_id: int
    created_at: datetime = Field(default_factory=_utc_now, sa_type=DateTime(timezone=True))
    user_uuid: str


class SupplyConsumption(SQLModel, table=True):
    """Stock that left a clinic (outbound): used on patients, or thrown away as expired."""

    id: int | None = Field(default=None, primary_key=True)
    supply_id: int = Field(foreign_key="medicalsupply.id", index=True)
    quantity: int
    consumption_type: str
    clinic_id: int
    created_at: datetime = Field(default_factory=_utc_now, sa_type=DateTime(timezone=True))
    user_uuid: str
