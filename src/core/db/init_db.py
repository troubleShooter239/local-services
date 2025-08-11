from loguru import logger

from src.core.config import AppSettings
from src.models.base import Base
from .create_suser import create_superuser
from .session import async_engine, async_session_factory


async def initialize_db(settings: AppSettings) -> None:
    async with async_engine.begin() as conn:
        logger.debug("Dropping all tables")
        await conn.run_sync(Base.metadata.drop_all)
        logger.debug("Creating database tables")
        await conn.run_sync(Base.metadata.create_all)

    logger.debug("Creating super user")
    async with async_session_factory() as async_session:
        await create_superuser(async_session, settings)
