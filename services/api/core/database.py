"""The two databases of the HealthCore API. The only module that connects to them.

It holds connections only. The queries are in the repository file of each feature.

- TinyDB (a local JSON file): suppliers and users.
- Supabase (PostgreSQL, through SQLModel): the inventory.

TinyDB: one JSON file holds every table: `suppliers`, `users` (login credentials), and
`profiles` later. Its path comes from TINYDB_PATH; a relative path starts from
the repo root, where the app is run.

Why one file: suppliers and users share a single database client instead of two.
The file is git-ignored because its data changes all the time and holds user data
(emails and password hashes).

Users stay in TinyDB only. The inventory tables in Supabase refer to a user by the
TinyDB user id, stored as `user_uuid`.
"""

from collections.abc import Iterator

from sqlmodel import Session, create_engine
from tinydb import TinyDB

from services.api.core.config import settings

settings.tinydb_path.parent.mkdir(parents=True, exist_ok=True)

db = TinyDB(settings.tinydb_path, indent=2)


def _database_url() -> str:
    """The Supabase connection string, with the installed driver named in it."""
    url = settings.database_url.get_secret_value()
    # Without this, SQLAlchemy looks for a newer driver that is not installed.
    return url.replace("postgresql://", "postgresql+psycopg2://", 1)


# One engine for the whole app. pool_pre_ping replaces connections that Supabase has closed.
engine = create_engine(_database_url(), pool_pre_ping=True)


def get_db() -> Iterator[Session]:
    """Give one request its own database session, and close it when the request ends."""
    with Session(engine) as session:
        yield session
