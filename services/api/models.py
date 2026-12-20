"""Supplier directory: allowed values and data models."""

import re
from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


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

# Each country has one currency (checked by SupplierCreate.currency_must_match_country)
CURRENCY_BY_COUNTRY = {Country.USA: Currency.USD, Country.UK: Currency.GBP}

DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class SupplierCreate(BaseModel):
    """Body of POST /suppliers. The server sets id and updated_at, never the client."""

    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1)
    country: Country
    categories: list[Category] = Field(min_length=1)
    monthly_rate: float = Field(gt=0)
    currency: Currency
    status: Status
    compliance_agreement: ComplianceAgreement | None = None
    contract_renewal_date: date | None = None
    contact_email: str | None = None  # plain text: the briefing sets no email format rule
    notes: str | None = None

    @field_validator("contract_renewal_date", mode="before")
    @classmethod
    def date_must_be_yyyy_mm_dd(cls, value):
        """Only None or a 'YYYY-MM-DD' string. The date type then rejects impossible dates."""
        if value is None:
            return value
        if not isinstance(value, str) or not DATE_PATTERN.fullmatch(value):
            raise ValueError("contract_renewal_date must use the format YYYY-MM-DD")
        return value

    @model_validator(mode="after")
    def currency_must_match_country(self):
        expected = CURRENCY_BY_COUNTRY[self.country]
        if self.currency != expected:
            raise ValueError(f"{self.country.value} suppliers must use {expected.value}")
        return self


class SupplierOut(SupplierCreate):
    """Response for every /suppliers route: the stored fields plus id and updated_at."""

    id: int
    updated_at: datetime  # set by the server on create and on every rate change; never null


class RateUpdate(BaseModel):
    """Body of PATCH /suppliers/{id}/rate."""

    monthly_rate: float = Field(gt=0)


class StatusUpdate(BaseModel):
    """Body of PATCH /suppliers/{id}/status."""

    status: Status