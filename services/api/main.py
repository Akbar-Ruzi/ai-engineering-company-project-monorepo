"""HealthCore API. Run from the repo root: uv run uvicorn services.api.main:app --reload"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from services.api.routers import auth, knowledge, suppliers, users

app = FastAPI(title="HealthCore API")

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
