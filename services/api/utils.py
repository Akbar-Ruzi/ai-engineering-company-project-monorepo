"""Small helpers shared by the API routes and scripts such as the seeder."""

from datetime import UTC, datetime


def current_utc_timestamp() -> str:
    """Current UTC time as text, because TinyDB stores plain JSON."""
    return datetime.now(UTC).isoformat()
