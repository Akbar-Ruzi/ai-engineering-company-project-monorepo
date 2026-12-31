"""The API's settings, read from .env once when the app starts.

This is the only file in the API that reads them; other files import `settings`. If a
setting is missing or wrong, the app does not start and the message names it.

The RAG code in data/ reads its own settings (LLM_*, EMBEDDING_MODEL, QDRANT_URL), so it
can run without the database and login settings below.
"""

from pathlib import Path

from pydantic import Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

API_DIR = Path(__file__).resolve().parent.parent  # services/api/
REPO_ROOT = API_DIR.parent.parent


class Settings(BaseSettings):
    """Each field is read from the variable with the same name in capital letters.

    A real environment variable wins over .env, which the tests use. SecretStr shows
    ******** when printed, so a secret does not end up in a log by accident.
    """

    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,  # an empty value counts as missing
        extra="ignore",  # .env also holds the RAG settings
    )

    database_url: SecretStr
    tinydb_path: Path = API_DIR / "data" / "healthcore_db.json"
    jwt_secret: SecretStr
    access_token_expire_minutes: int = Field(gt=0)
    seed_user_email: str | None = None  # only the inventory seed script needs it


def load_settings() -> Settings:
    """Read and check the settings, or stop with a message that names the wrong ones."""
    try:
        return Settings()
    except ValidationError as error:
        problems = [
            f"{str(problem['loc'][0]).upper()}: {problem['msg']}"
            for problem in error.errors()
        ]
    # Raised outside the `except`, because pydantic's own error can show secret values.
    raise RuntimeError(
        "Check these settings in .env (see .env.example):\n" + "\n".join(problems)
    )


settings = load_settings()
