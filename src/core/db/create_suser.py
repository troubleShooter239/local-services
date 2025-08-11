from loguru import logger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import AppSettings
from src.core.security import get_password_hash
from src.models.extra import Roles
from src.models.users import User


async def create_superuser(session: AsyncSession, settings: AppSettings) -> None:
    if not (await session.execute(
        select(User).where(User.email == settings.suser_email))).scalar_one_or_none():
        session.add(User(
            email=settings.suser_email,
            password=get_password_hash(settings.suser_pass),
            role=Roles.ADMIN,
            surname=settings.suser_surname,
            name=settings.suser_name,
            patronymic=settings.suser_patronymic
        ))
        await session.commit()
    else:
        logger.debug("Superuser already exists.")
