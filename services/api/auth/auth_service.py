"""Login rules: decide whether an email and password belong to an active user."""

from services.api.core.security import verify_password
from services.api.users import user_service
from services.api.users.user_models import User


def authenticate_user(email: str, password: str) -> User | None:
    """Return the user if the email and password are right, otherwise None.

    An unknown email, a wrong password and a deactivated account all give None, so
    the login route can answer with the same message and not reveal which emails exist.
    """
    user = user_service.get_user_by_email(email)
    if user is None or not user.is_active:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
