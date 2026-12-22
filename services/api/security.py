"""Security helpers for the HealthCore API: password hashing (and, later, login tokens).

Passwords are never stored or compared in plain text. They are hashed with bcrypt
through libpass, a maintained drop-in replacement for passlib, so the import below
still says `passlib`.
"""

from passlib.hash import bcrypt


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
