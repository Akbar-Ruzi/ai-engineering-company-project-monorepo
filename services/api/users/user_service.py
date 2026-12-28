"""User service: the business rules for users, kept apart from the API routes.

Routes call these functions; these functions call user_repository.py to read and write.
There is no FastAPI code here, so the same rules work from routes, scripts and tests.
"""

from uuid import uuid4

from services.api.core.security import hash_password, verify_password
from services.api.core.utils import current_utc_timestamp
from services.api.users import user_repository
from services.api.users.user_models import Role, User
from services.api.users.user_schemas import UserCreate, normalize_email


class EmailAlreadyRegisteredError(Exception):
    """Raised when someone registers with an email that already has an account."""


def create_user(data: UserCreate) -> User:
    """Register a new user and return it.

    The password is hashed before saving, and every new user gets the `user` role.
    Raises EmailAlreadyRegisteredError if the email is already used.
    """
    if user_repository.find_user_by_email(data.email) is not None:
        raise EmailAlreadyRegisteredError(data.email)

    user = User(
        id=str(uuid4()),
        email=data.email,
        hashed_password=hash_password(data.password),
        is_active=True,
        role=Role.USER,
        created_at=current_utc_timestamp(),
    )
    # mode="json" turns the role and the date into plain text that TinyDB can save.
    user_repository.insert_user(user.model_dump(mode="json"))
    return user


def get_user_by_email(email: str) -> User | None:
    """Find a user by email, ignoring case and spaces. None if there is no such user."""
    try:
        email = normalize_email(email)
    except ValueError:
        return None  # not a valid email, so no user can have it
    record = user_repository.find_user_by_email(email)
    return User(**record) if record else None


def get_user_by_id(user_id: str) -> User | None:
    """Find a user by id. None if there is no such user."""
    record = user_repository.find_user_by_id(user_id)
    return User(**record) if record else None


def authenticate_user(email: str, password: str) -> User | None:
    """Return the user if the email and password are right, otherwise None.

    An unknown email, a wrong password and a deactivated account all give None, so
    the login route can answer with the same message and not reveal which emails exist.
    """
    user = get_user_by_email(email)
    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
