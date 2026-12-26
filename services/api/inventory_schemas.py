"""Inventory request and response schemas: what the API accepts and what it returns.

The `...Create` schemas check the data sent by the client; a wrong value gives 422.
They have no `id`, `created_at`, `user_uuid` or `current_stock`, because the server sets
or calculates those. If a client sends them anyway, they are ignored.
"""

from datetime import datetime
from enum import Enum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field


class SupplyCategory(str, Enum):
    PPE = "ppe"
    WOUND_CARE = "wound_care"
    DIAGNOSTICS = "diagnostics"
    MEDICATIONS = "medications"
    CONSUMABLES = "consumables"


class SupplyUnit(str, Enum):
    BOX = "box"
    UNIT = "unit"
    PACK = "pack"
    VIAL = "vial"


class SupplyCountry(str, Enum):
    """The inventory uses "US", while the supplier directory uses "USA"."""

    US = "US"
    UK = "UK"


class ConsumptionType(str, Enum):
    CLINICAL_USE = "clinical_use"
    EXPIRY_WASTE = "expiry_waste"


class OrderType(str, Enum):
    INBOUND = "inbound"
    OUTBOUND = "outbound"


# The upper limit is the largest number a PostgreSQL integer column can hold.
Quantity = Annotated[int, Field(gt=0, le=2_147_483_647)]
# HealthCore has 12 clinics.
ClinicId = Annotated[int, Field(ge=1, le=12)]


# --- Supplies ---


class MedicalSupplyCreate(BaseModel):
    """Body of POST /inventory/products."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1)
    sku: str = Field(min_length=1)
    category: SupplyCategory
    unit: SupplyUnit
    country: SupplyCountry


class SupplySummary(MedicalSupplyCreate):
    """The supply shown inside each order. It has no stock, because that is not order data."""

    model_config = ConfigDict(from_attributes=True)

    id: int


class MedicalSupplyRead(SupplySummary):
    """A supply as returned by the API, with its calculated stock."""

    current_stock: int


# --- Deliveries (inbound) ---


class SupplyDeliveryCreate(BaseModel):
    """Body of POST /inventory/orders/inbound."""

    model_config = ConfigDict(str_strip_whitespace=True)

    supply_id: int
    quantity: Quantity
    vendor_name: str = Field(min_length=1)
    clinic_id: ClinicId


class SupplyDeliveryRead(SupplyDeliveryCreate):
    """A saved delivery."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    user_uuid: str


# --- Consumptions (outbound) ---


class SupplyConsumptionCreate(BaseModel):
    """Body of POST /inventory/orders/outbound."""

    supply_id: int
    quantity: Quantity
    consumption_type: ConsumptionType
    clinic_id: ClinicId


class SupplyConsumptionRead(SupplyConsumptionCreate):
    """A saved consumption."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    user_uuid: str


# --- Order list ---


class OrderRead(BaseModel):
    """One row of GET /inventory/orders: a delivery or a consumption, with its supply.

    `order_type` is needed because a delivery and a consumption can have the same id.
    """

    order_type: OrderType
    id: int
    supply_id: int
    supply: SupplySummary
    quantity: int
    clinic_id: int
    vendor_name: str | None = None  # deliveries only
    consumption_type: ConsumptionType | None = None  # consumptions only
    created_at: datetime
    user_uuid: str
