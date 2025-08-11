from fastapi import APIRouter, Request, Response
from loguru import logger

from src.api.deps import db_d, form_data_d
from src.core.auth import authenticate
from src.core.queries import get_user_by_id
from src.core.config import settings
from src.core.exceptions import EntityNotFound, Unauthorized
from src.core.security import create_access_token, issue_tokens, verify_refresh_token
from src.schemas.auth import Token

# TODO: Add OAUTH2(Google, Apple)

router = APIRouter(tags=['login'])


@router.post("/login", response_model=Token)
async def login_for_access_token(db: db_d, response: Response, form_data: form_data_d) -> dict[str, str]:
    """
    Authenticate user and issue JWT access & refresh tokens.

    This endpoint validates user credentials, and if valid, issues
    an access token and a refresh token (set as an HTTP-only cookie).

    Args:
        db (AsyncSession): SQLAlchemy async database session dependency.
        response (Response): FastAPI response object used to set cookies.
        form_data (OAuth2PasswordRequestForm): Form data containing
            username (email) and password.

    Returns:
        dict[str, str]: Dictionary containing `access_token` and `token_type`.

    Raises:
        EntityNotFound: If the user with given credentials does not exist
            or the password is incorrect.
    """
    user = await authenticate(db, form_data.username, form_data.password)
    if not user:
        logger.debug(f"User with email: {form_data.username} is not found")
        raise EntityNotFound

    return issue_tokens(response, user, settings.security)


@router.post("/refresh", response_model=Token)
async def refresh(request: Request, db: db_d) -> dict[str, str]:
    """
    Refresh the JWT access token using a valid refresh token.

    This endpoint reads the refresh token from cookies, validates it,
    and issues a new access token without requiring user credentials again.

    Args:
        request (Request): FastAPI request object containing cookies.
        db (AsyncSession): SQLAlchemy async database session dependency.

    Returns:
        dict[str, str]: Dictionary containing `access_token` and `token_type`.

    Raises:
        Unauthorized: If the refresh token is missing, invalid, expired,
            or the corresponding user no longer exists.
    """
    refresh_token = request.cookies.get("refresh_token")
    if not refresh_token:
        raise Unauthorized

    user_data = await verify_refresh_token(refresh_token, settings.security)
    user = await get_user_by_id(db, int(user_data.sub))
    if not user:
        raise Unauthorized

    return {
        "access_token": create_access_token(user.id, user.email, user.role, settings.security),
        "token_type": "bearer"
    }
