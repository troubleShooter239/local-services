from functools import lru_cache
from typing import Annotated, Type, TypeVar

from fastapi import Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.auth import get_user_by_email, authenticate
from src.core.config import settings
from src.core.db.session import get_async_session
from src.core.exceptions import EntityNotFound
from src.core.s3 import S3Client
from src.core.security import oauth2_scheme, verify_access_token
from src.models.banners import Banner
from src.models.base import Base
from src.models.businesses import Business
from src.models.items import Place
from src.models.users import User
from src.schemas.auth import AccessPayload
from src.schemas.validators import Email, Password

db_d = Annotated[AsyncSession, Depends(get_async_session)]


@lru_cache()
def get_s3client() -> S3Client:
    return S3Client(settings.s3)


s3_d = Annotated[S3Client, Depends(get_s3client)]


async def get_user_or_none(db: db_d, email: Email) -> User | None:
    return await get_user_by_email(db, email)


get_user_or_none_d = Annotated[User | None, Depends(get_user_or_none)]


async def authenticate_user(db: db_d, email: Email, password: Password) -> User:
    return await authenticate(db, email, password.get_secret_value())


authenticate_d = Annotated[User, Depends(authenticate_user)]

form_data_d = Annotated[OAuth2PasswordRequestForm, Depends()]

oauth2_scheme_d = Annotated[str, Depends(oauth2_scheme)]


async def get_current_user(token: oauth2_scheme_d) -> AccessPayload:
    return await verify_access_token(token, settings.security)


current_user_d = Annotated[AccessPayload, Depends(get_current_user)]

T = TypeVar("T", bound=Base)


async def get_entity_or_404(db: AsyncSession, model: Type[T], id_: int) -> T:
    instance = (await db.execute(select(model).filter_by(id=id_))).scalar_one_or_none()
    if not instance:
        raise EntityNotFound
    return instance


async def _business_or_404(db: db_d, business_id: int) -> Business:
    return await get_entity_or_404(db, Business, business_id)


get_business_d = Annotated[Business, Depends(_business_or_404)]


async def _place_or_404(place_id: int, db: db_d) -> Place:
    return await get_entity_or_404(db, Place, place_id)


get_place_d = Annotated[Place, Depends(_place_or_404)]


async def _banner_or_404(db: db_d, banner_id: int) -> Banner:
    return await get_entity_or_404(db, Banner, banner_id)


get_banner_d = Annotated[Banner, Depends(_banner_or_404)]
