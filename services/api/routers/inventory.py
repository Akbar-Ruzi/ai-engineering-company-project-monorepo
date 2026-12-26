"""Inventory routes: medical supplies, deliveries (inbound) and consumptions (outbound)."""

from fastapi import APIRouter, Depends

from services.api.dependencies import get_current_user

# The login check is on the router, so no inventory route can be left open by mistake.
router = APIRouter(
    prefix="/inventory",
    tags=["inventory"],
    dependencies=[Depends(get_current_user)],
)
