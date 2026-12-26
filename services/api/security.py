"""Security helpers for the HealthCore API: password hashing and login tokens (JWT).

Passwords are never stored or compared in plain text. They are hashed with bcrypt
through libpass, a maintained drop-in replacement for passlib, so the import below
still says `passlib`.

Login tokens are signed with JWT_SECRET and expire after ACCESS_TOKEN_EXPIRE_MINUTES,
both read from .env so the secret is never written in the code.
"""

import os
from datetime import UTC, datetime, timedelta

from dotenv import load_dotenv
from jose import JWTError, jwt
from passlib.hash import bcrypt

load_dotenv()

# HS256 signs and checks tokens with the same secret, which fits one API that both
# creates and reads its own tokens.
JWT_ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    """Return a bcrypt hash of the password. A new random salt is used every time."""
    return bcrypt.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """True if the password matches the stored hash, otherwise False.

    A damaged or unreadable hash counts as a mismatch instead of crashing the request.
    """
    try:
        return bcrypt.verify(password, hashed_password)
    except ValueError:
        return False


def _jwt_secret() -> str:
    """The signing secret from .env. Stops with a clear message if it is missing."""
    secret = os.getenv("JWT_SECRET")
    if not secret:
        raise RuntimeError("JWT_SECRET is not set. Add it to .env (see .env.example).")
    return secret


def _token_lifetime() -> timedelta:
    """How long a token stays valid, from ACCESS_TOKEN_EXPIRE_MINUTES in .env."""
    value = os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES")
    if not value or not value.isdigit() or int(value) <= 0:
        raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be a whole number of minutes above 0.")
    return timedelta(minutes=int(value))


def create_access_token(user_id: str) -> str:
    """Create a signed login token for this user.

    The token carries the user's TinyDB id as `sub` (subject), which other modules
    store as `user_uuid`, and `exp`, the moment it stops being valid.
    """
    claims = {
        "sub": user_id,
        "exp": datetime.now(UTC) + _token_lifetime(),
    }
    return jwt.encode(claims, _jwt_secret(), algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> str | None:
    """Return the user id inside a valid token, otherwise None.

    The token is rejected if its signature does not match JWT_SECRET, if it has
    expired, or if `sub` or `exp` is missing. Only HS256 is accepted, so a token
    cannot pick a weaker algorithm for itself.
    """
    try:
        claims = jwt.decode(
            token,
            _jwt_secret(),
            algorithms=[JWT_ALGORITHM],
            options={"require_exp": True, "require_sub": True},
        )
    except JWTError:
        return None
    user_id = claims.get("sub")
    return user_id if isinstance(user_id, str) and user_id else None
