from typing import Literal

from pydantic import BaseModel

from src.models.extra import Roles
from .validators import Email, StrName


class RefreshPayload(BaseModel):
    sub: str
    type: Literal['refresh']
    exp: int


class AccessPayload(BaseModel):
    sub: str
    email: Email
    role: Roles
    type: Literal['access']
    exp: int


class RegisterRequest(BaseModel):
    role: Roles
    surname: StrName | None = None
    name: StrName
    patronymic: StrName | None = None


class Token(BaseModel):
    access_token: str
    token_type: str = 'bearer'
