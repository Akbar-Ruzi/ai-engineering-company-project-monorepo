"""Supplier directory: the allowed values, and the currency of each country."""

from enum import Enum


class Category(str, Enum):
    """Supplier categories, copied word for word from the supplier briefing."""

    MEDICAL_SUPPLIES = "medical_supplies"
    LABORATORY_SERVICES = "laboratory_services"
    PHARMACEUTICAL = "pharmaceutical"
    CLINICAL_SOFTWARE = "clinical_software"
    IT_INFRASTRUCTURE = "it_infrastructure"
    HR_AND_PAYROLL_SOFTWARE = "hr_and_payroll_software"
    CLEANING_AND_FACILITIES = "cleaning_and_facilities"
    PATIENT_COMMUNICATION = "patient_communication"
    BILLING_AND_CODING_SOFTWARE = "billing_and_coding_software"
    TRAINING_PLATFORMS = "training_platforms"


class Status(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"


class Country(str, Enum):
    USA = "USA"
    UK = "UK"


class Currency(str, Enum):
    USD = "USD"
    GBP = "GBP"


class ComplianceAgreement(str, Enum):
    BAA = "BAA"
    DPA = "DPA"
    BOTH = "both"


# Plain lists, handy for checks and for the seeder
VALID_CATEGORIES = [c.value for c in Category]
VALID_STATUSES = [s.value for s in Status]

# Each country has one currency (checked in supplier_schemas.py)
CURRENCY_BY_COUNTRY = {Country.USA: Currency.USD, Country.UK: Currency.GBP}
