"""Authentication utilities."""
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from .queries import get_user_by_email
from src.models import User
from .exceptions import EntityNotFound
from .security import verify_password


async def authenticate(db: AsyncSession, email: str, password: str) -> User:
    """
    Authenticate a user by email and password.

    Args:
        db (AsyncSession): SQLAlchemy async session.
        email (str): User's email address.
        password (str): Plain-text password.

    Returns:
        User: Authenticated user object.

    Raises:
        EntityNotFound: If user is not found or password is incorrect.
    """
    user = await get_user_by_email(db, email)
    if not user or not verify_password(password, user.password):
        logger.debug(f"User with email: {email} is not found")
        raise EntityNotFound
    return user
