"""Auth endpoints. For now: log in and get a token."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from services.api import user_service
from services.api.security import create_access_token
from services.api.user_models import Token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=Token)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends(OAuth2PasswordRequestForm)]) -> Token:
    """Log in with email and password, and get a token for the protected routes.

    The login is a form, not JSON, because the Authorize button in /docs sends the
    login as a form. (The button itself appears once a protected route uses the
    OAuth2PasswordBearer scheme in security.py.) The form calls the email field
    `username`, as the OAuth2 standard does: type your email there.

    401 with the same message for an unknown email, a wrong password or a deactivated
    account, so the answer never reveals which emails have an account.
    """
    user = user_service.authenticate_user(form.username, form.password)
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
