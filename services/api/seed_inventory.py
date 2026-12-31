"""Fill an empty inventory with example data. Run from the repo root:

    uv run python -m services.api.seed_inventory

The example orders belong to the user whose email is in SEED_USER_EMAIL (.env). Register
that user first with POST /users. If there are already supplies, nothing is added.

The six supplies come from the project briefing, which gives no order quantities. The
quantities, clinics and vendors below are example values.
"""

import sys

from sqlmodel import Session, SQLModel

from services.api.core.config import settings
from services.api.core.database import engine
from services.api.inventory import inventory_repository
from services.api.inventory.inventory_models import (
    MedicalSupply,
    SupplyConsumption,
    SupplyDelivery,
)
from services.api.inventory.inventory_schemas import (
    MedicalSupplyCreate,
    SupplyConsumptionCreate,
    SupplyDeliveryCreate,
)
from services.api.users import user_service

# name, sku, category, unit, country
SUPPLIES = [
    ("Nitrile gloves (box of 100)", "HCR-PPE-001", "ppe", "box", "US"),
    ("Surgical mask (pack of 50)", "HCR-PPE-002", "ppe", "pack", "UK"),
    ("Adhesive wound dressing", "HCR-WND-001", "wound_care", "box", "US"),
    ("Rapid strep test kit", "HCR-DIAG-001", "diagnostics", "unit", "US"),
    ("Blood glucose test strips (50)", "HCR-DIAG-002", "diagnostics", "box", "UK"),
    ("0.9% Saline solution 500ml", "HCR-MED-001", "medications", "vial", "US"),
]

# sku, quantity, clinic_id, vendor_name
DELIVERIES = [
    ("HCR-PPE-001", 100, 1, "MedLine Industries"),
    ("HCR-PPE-001", 50, 5, "Bound Tree Medical"),
    ("HCR-PPE-002", 80, 10, "Cardinal Health UK"),
    ("HCR-DIAG-001", 40, 3, "Bound Tree Medical"),
]

# sku, quantity, clinic_id, consumption_type
CONSUMPTIONS = [
    ("HCR-PPE-001", 30, 1, "clinical_use"),
    ("HCR-PPE-002", 10, 10, "expiry_waste"),
    ("HCR-DIAG-001", 15, 3, "clinical_use"),
]


def seed(session: Session, user_uuid: str) -> bool:
    """Add the example data. Returns False, and adds nothing, if there are supplies already.

    Everything is saved with one commit at the end, so an error never leaves half of the
    data behind. The schemas check the values, like they do for a request to the API.
    """
    if inventory_repository.list_supplies(session):
        return False

    supply_ids = {}
    for name, sku, category, unit, country in SUPPLIES:
        data = MedicalSupplyCreate(
            name=name, sku=sku, category=category, unit=unit, country=country
        )
        supply = MedicalSupply(**data.model_dump(mode="json"))
        inventory_repository.insert_supply(session, supply)
        supply_ids[sku] = supply.id

    for sku, quantity, clinic_id, vendor_name in DELIVERIES:
        data = SupplyDeliveryCreate(
            supply_id=supply_ids[sku],
            quantity=quantity,
            clinic_id=clinic_id,
            vendor_name=vendor_name,
        )
        delivery = SupplyDelivery(**data.model_dump(mode="json"), user_uuid=user_uuid)
        inventory_repository.insert_delivery(session, delivery)

    for sku, quantity, clinic_id, consumption_type in CONSUMPTIONS:
        data = SupplyConsumptionCreate(
            supply_id=supply_ids[sku],
            quantity=quantity,
            clinic_id=clinic_id,
            consumption_type=consumption_type,
        )
        consumption = SupplyConsumption(
            **data.model_dump(mode="json"), user_uuid=user_uuid
        )
        inventory_repository.insert_consumption(session, consumption)

    session.commit()
    return True


def main() -> None:
    user = user_service.get_user_by_email(settings.seed_user_email or "")
    if user is None:
        sys.exit(
            "SEED_USER_EMAIL in .env is not the email of a registered user. "
            "Register the user with POST /users first, or correct the email."
        )

    SQLModel.metadata.create_all(engine)  # in case the API was never started
    with Session(engine) as session:
        added = seed(session, user.id)

    if added:
        print(
            f"Added {len(SUPPLIES)} supplies, {len(DELIVERIES)} deliveries "
            f"and {len(CONSUMPTIONS)} consumptions."
        )
    else:
        print("There are already supplies in the inventory, so nothing was added.")


if __name__ == "__main__":
    main()
