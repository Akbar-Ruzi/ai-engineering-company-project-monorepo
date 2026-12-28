"""Supplier request and response schemas: what the API accepts and what it returns."""

import re
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from services.api.suppliers.supplier_models import (
    CURRENCY_BY_COUNTRY,
    Category,
    ComplianceAgreement,
    Country,
    Currency,
    Status,
)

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
