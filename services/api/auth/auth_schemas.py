"""Login response schema. The login request is a form that FastAPI already provides."""

from typing import Literal

from pydantic import BaseModel


class Token(BaseModel):
    """Response of POST /auth/login: the signed token and how to send it.

    `token_type` is always "bearer": the client sends the token back in the header
    `Authorization: Bearer <access_token>`.
    """

    access_token: str
    token_type: Literal["bearer"] = "bearer"
