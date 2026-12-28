"""HealthCore API. Run from the repo root: uv run uvicorn services.api.main:app --reload"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

from services.api.core.database import engine

# Not used by name here: importing the models registers their tables with SQLModel.
from services.api.inventory import inventory_models  # noqa: F401
from services.api.routers import auth, inventory, knowledge, suppliers, users


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    """Before the first request, create the inventory tables that do not exist yet."""
    SQLModel.metadata.create_all(engine)
    yield


app = FastAPI(title="HealthCore API", lifespan=lifespan)

# Let the backoffice (served on localhost:3000) call this API from the browser.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)

app.include_router(knowledge.router)
app.include_router(suppliers.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(inventory.router)
