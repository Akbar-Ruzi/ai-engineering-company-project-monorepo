"""Auth endpoints: log in to get a token, and see who the token belongs to."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from services.api.auth import auth_service
from services.api.auth.auth_schemas import Token
from services.api.core.dependencies import get_current_user
from services.api.core.security import create_access_token
from services.api.users.user_models import User
from services.api.users.user_schemas import UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends(OAuth2PasswordRequestForm)]) -> Token:
    """Log in with email and password, and get a token for the protected routes.

    The login is a form, not JSON, because the Authorize button in /docs sends the
    login as a form. (The button itself appears once a protected route uses the
    OAuth2PasswordBearer scheme in dependencies.py.) The form calls the email field
    `username`, as the OAuth2 standard does: type your email there.

    401 with the same message for an unknown email, a wrong password or a deactivated
    account, so the answer never reveals which emails have an account.
    """
    user = auth_service.authenticate_user(form.username, form.password)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # return Token(access_token=create_access_token(user.id))
    access_token = create_access_token(user.id)
    token = Token(access_token=access_token)
    return token


@router.get("/me", response_model=UserRead)
def read_me(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Return the logged-in user, without the password hash.

    Needs a valid token in the "Authorization: Bearer <token>" header. With no token,
    or a token that is invalid, expired or belongs to a deactivated account: 401.
    """
    return user
