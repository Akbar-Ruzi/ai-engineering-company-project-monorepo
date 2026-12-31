"""User endpoints. For now: register a new user."""

from fastapi import APIRouter, HTTPException, status

from services.api.users import user_service
from services.api.users.user_models import User
from services.api.users.user_schemas import UserCreate, UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(body: UserCreate) -> User:
    """Register a new user. Public: no login needed, because this is how an account is created.

    The password is stored only as a hash, and every new user gets the `user` role.
    The response never contains the password or its hash.
    409 if the email already has an account.
    """
    try:
        return user_service.create_user(body)
    except user_service.EmailAlreadyRegisteredError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )
