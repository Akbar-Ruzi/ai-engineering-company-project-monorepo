"""Security helpers for the HealthCore API: password hashing and login tokens (JWT).

Passwords are never stored or compared in plain text. They are hashed with bcrypt
through libpass, a maintained drop-in replacement for passlib, so the import below
still says `passlib`.

Login tokens are signed with JWT_SECRET and expire after ACCESS_TOKEN_EXPIRE_MINUTES,
both read from .env (see config.py) so the secret is never written in the code.
"""

from datetime import UTC, datetime, timedelta

from jose import JWTError, jwt
from passlib.hash import bcrypt

from services.api.core.config import settings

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


def create_access_token(user_id: str) -> str:
    """Create a signed login token for this user.

    The token carries the user's TinyDB id as `sub` (subject), which other modules
    store as `user_uuid`, and `exp`, the moment it stops being valid.
    """
    lifetime = timedelta(minutes=settings.access_token_expire_minutes)
    claims = {
        "sub": user_id,
        "exp": datetime.now(UTC) + lifetime,
    }
    return jwt.encode(
        claims, settings.jwt_secret.get_secret_value(), algorithm=JWT_ALGORITHM
    )


def decode_access_token(token: str) -> str | None:
    """Return the user id inside a valid token, otherwise None.

    The token is rejected if its signature does not match JWT_SECRET, if it has
    expired, or if `sub` or `exp` is missing. Only HS256 is accepted, so a token
    cannot pick a weaker algorithm for itself.
    """
    try:
        claims = jwt.decode(
            token,
            settings.jwt_secret.get_secret_value(),
            algorithms=[JWT_ALGORITHM],
            options={"require_exp": True, "require_sub": True},
        )
    except JWTError:
        return None
    user_id = claims.get("sub")
    return user_id if isinstance(user_id, str) and user_id else None
