from fastapi import APIRouter, Cookie, Response

from src.api.deps import oauth2_scheme_d
from src.core.config import settings
from src.core.exceptions import Unauthorized
from src.core.security import blacklist_token

router = APIRouter(tags=['logout'])


@router.post("/logout")
async def logout(
    response: Response, access_token: oauth2_scheme_d,
    refresh_token: str | None = Cookie(None, alias="refresh_token"),
) -> dict[str, str]:
    """
    Logout user by blacklisting access and refresh tokens.

    This endpoint invalidates the current user's JWT tokens (both access and refresh)
    by adding them to a token blacklist, and removes the refresh token from cookies.

    Args:
        response (Response): FastAPI response object for setting/deleting cookies.
        access_token (str): JWT access token obtained via OAuth2 scheme.
        refresh_token (str | None): Refresh token stored in cookies. Defaults to `None`.

    Raises:
        Unauthorized: If refresh token is missing in cookies.

    Returns:
        dict[str, str]: A message confirming successful logout.
    """
    if not refresh_token:
        raise Unauthorized

    await blacklist_token(access_token, settings.security)
    await blacklist_token(refresh_token, settings.security)

    response.delete_cookie(key="refresh_token")

    return {"message": "Logged out successfully"}
