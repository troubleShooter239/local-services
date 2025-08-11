from datetime import timedelta, datetime, timezone
from enum import Enum
from random import randint
from typing import Any, Type, TypeVar

from fastapi import HTTPException, Response, status
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError, encode, decode
from loguru import logger
from passlib.context import CryptContext
from pydantic import ValidationError

from src.models import User
from .config import SecuritySettings
from .redis import redis_client
from ..schemas.auth import AccessPayload, RefreshPayload


class TokenType(str, Enum):
    """Enumeration of JWT token types."""
    ACCESS = "access"
    REFRESH = "refresh"

# OAuth2 scheme for extracting Bearer token from request
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login")


def create_access_token(user_id: int, email: str, role: str, security: SecuritySettings) -> str:
    """Generate a signed JWT access token.

    Args:
        user_id (int): User's unique identifier.
        email (str): User's email address.
        role (str): User's role in the system.
        security (SecuritySettings): Application security configuration.

    Returns:
        str: Encoded JWT access token.
    """
    return encode({
        "sub": str(user_id),
        "email": email,
        "role": role,
        "type": TokenType.ACCESS,
        "exp": int((datetime.now(timezone.utc) + timedelta(
            minutes=security.access_expire_minutes)).timestamp())
    }, security.secret_key.get_secret_value(), security.algorithm)


def create_refresh_token(user_id: int, security: SecuritySettings) -> str:
    """Generate a signed JWT refresh token.

    Args:
        user_id (int): User's unique identifier.
        security (SecuritySettings): Application security configuration.

    Returns:
        str: Encoded JWT refresh token.
    """
    return encode({
        "sub": str(user_id),
        "type": TokenType.REFRESH,
        "exp": int(
            (datetime.now(timezone.utc) + timedelta(days=security.refresh_expire_days)).timestamp())
    }, security.secret_key.get_secret_value(), security.algorithm)


def decode_token(token: str, security: SecuritySettings) -> dict[str, Any]:
    """Decode and validate a JWT token.

    Args:
        token (str): JWT token string.
        security (SecuritySettings): Application security configuration.

    Returns:
        dict[str, Any]: Decoded JWT payload.

    Raises:
        HTTPException: If token is invalid or cannot be decoded.
    """
    try:
        return decode(
            token,
            security.secret_key.get_secret_value(),
            [security.algorithm],
        )
    except InvalidTokenError as e:
        logger.warning(f'Invalid JWT: {e}')
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Could not decode JWT", {"WWW-Authenticate": "Bearer"}
        )


async def blacklist_token(token: str, settings: SecuritySettings) -> None:
    """Add a token to the blacklist in Redis until its expiration.

    Args:
        token (str): JWT token string.
        settings (SecuritySettings): Application security configuration.
    """
    payload = decode(token, settings.secret_key.get_secret_value(), algorithms=[settings.algorithm])
    exp_timestamp = payload.get('exp')
    if exp_timestamp:
        await redis_client.set(f"bl:{token}", "1", exat=int(exp_timestamp))


async def is_token_blacklisted(token: str) -> bool:
    """Check if a token is blacklisted.

    Args:
        token (str): JWT token string.

    Returns:
        bool: True if token is blacklisted, False otherwise.
    """
    return await redis_client.exists(f"bl:{token}") == 1


T = TypeVar('T', AccessPayload, RefreshPayload)


async def verify_token(token: str, security: SecuritySettings, payload_type: Type[T]) -> T:
    """Verify token validity and payload structure.

    Args:
        token (str): JWT token string.
        security (SecuritySettings): Application security configuration.
        payload_type (Type[T]): Pydantic model class for payload validation.

    Returns:
        T: Validated token payload.

    Raises:
        HTTPException: If token is blacklisted or invalid.
    """
    if await is_token_blacklisted(token):
        logger.debug("Refresh token is blacklisted")
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Token is blacklisted", {"WWW-Authenticate": "Bearer"},
        )
    try:
        return payload_type(**decode_token(token, security))
    except ValidationError as e:
        logger.error(f'Validate JWT error: {e}')
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Could not validate credentials",
            {"WWW-Authenticate": "Bearer"}
        )


async def verify_access_token(token: str, security: SecuritySettings) -> AccessPayload:
    """Verify and decode an access token."""
    return await verify_token(token, security, AccessPayload)


async def verify_refresh_token(token: str, security: SecuritySettings) -> RefreshPayload:
    """Verify and decode a refresh token."""
    return await verify_token(token, security, RefreshPayload)


def generate_confirmation_code() -> int:
    """Generate a random 6-digit confirmation code."""
    return randint(100000, 999999)


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain-text password against a hashed password."""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def issue_tokens(response: Response, user: User, settings: SecuritySettings) -> dict[str, str]:
    """Generate and set authentication tokens for a user.

    This function:
        - Sets an HTTP-only secure cookie with the refresh token.
        - Returns an access token in the response body.

    Args:
        response (Response): FastAPI response object.
        user (User): Authenticated user instance.
        settings (SecuritySettings): Application security configuration.

    Returns:
        dict[str, str]: Dictionary with access token and token type.
    """
    response.set_cookie(
        "refresh_token",
        create_refresh_token(user.id, settings),
        int(settings.refresh_expire_days) * 86400,  # 86400 seconds in a day
        secure=True,
        httponly=True,
        samesite="lax",
    )

    return {
        "access_token": create_access_token(user.id, user.email, user.role, settings),
        "token_type": "bearer"
    }
