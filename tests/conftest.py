"""Shared test setup: no real secrets, services or databases are used by the tests."""

import os
import tempfile
from pathlib import Path

# data.process.rag builds an OpenAI client at import time, which requires an API key.
# A dummy key lets the tests import it on machines without a .env (e.g. CI).
# Every OpenAI / Qdrant call is mocked in the tests, so this key is never used.
os.environ.setdefault("LLM_API_KEY", "test-key")

# The API reads its settings when it is imported, and values set here win over .env.
# So the tests can never reach Supabase or the real users file. The folder is deleted
# when the tests end.
_temp_dir = tempfile.TemporaryDirectory(prefix="healthcore-tests-")
_temp_path = Path(_temp_dir.name)
os.environ["DATABASE_URL"] = f"sqlite:///{_temp_path / 'inventory.db'}"
os.environ["TINYDB_PATH"] = str(_temp_path / "tinydb.json")
os.environ["JWT_SECRET"] = "only-for-tests-0123456789abcdef0123456789abcdef"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"
