from pydantic import BaseModel

from src.models.extra import Roles
from src.schemas.validators import Email


class UserCreate(BaseModel):
    email: str
    password: str
    role: Roles


class UserRead(BaseModel):
    id: int
    email: str
    password: str


class UserUpdate(BaseModel):
    email: str | None
    password: str | None
    role: Roles | None


class SendEmailNotificationRequest(BaseModel):
    sub: str
    email: Email
    body: str
