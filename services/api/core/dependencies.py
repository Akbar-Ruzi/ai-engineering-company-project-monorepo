"""Shared FastAPI dependencies for the HealthCore API.

`get_current_user` protects a route: add it with `Depends` and the route only runs
for a logged-in, active user. It lives here and not in security.py because it needs
user_service, and user_service already imports security.py for password hashing.
"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from services.api.core.security import decode_access_token
from services.api.users.user_models import User
from services.api.users.user_service import get_user_by_id

# Reads the token from the "Authorization: Bearer <token>" header. With no header it
# answers 401 "Not authenticated" before the route runs. tokenUrl tells Swagger where
# to log in, which adds the Authorize button to /docs.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    """Return the user the token belongs to, or stop the request with 401.

    A bad signature, an expired token, a deleted user and a deactivated account all
    give the same answer, so the response does not reveal which check failed.
    """
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    user_id = decode_access_token(token)
    if user_id is None:
        raise credentials_error
    user = get_user_by_id(user_id)
    if user is None or not user.is_active:
        raise credentials_error
    return user
