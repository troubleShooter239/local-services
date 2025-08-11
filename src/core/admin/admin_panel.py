import base64
import binascii

from fastapi import FastAPI
from sqladmin import Admin
from sqlalchemy.ext.asyncio import AsyncEngine
from starlette.authentication import AuthCredentials, AuthenticationBackend, AuthenticationError, \
    SimpleUser
from starlette.middleware import Middleware
from starlette.middleware.authentication import AuthenticationMiddleware
from starlette.requests import HTTPConnection
from starlette.responses import Response, JSONResponse

from src.core.admin.model_views import Banner_, Business_, Category_, Favorite_, Place_, \
    SubCategory_, User_, Visit_
from src.core.auth import authenticate
from src.core.db.session import async_session_factory
from src.models.extra import Roles


class BasicAuthMiddleware(AuthenticationMiddleware):
    @staticmethod
    def default_on_error(conn: HTTPConnection, exc: Exception) -> Response:
        if isinstance(exc, AuthenticationError):
            return JSONResponse(
                status_code=401,
                content={"message": "Basic authentication"},
                headers={"WWW-Authenticate": "Basic"}
            )
        else:
            return AuthenticationMiddleware.default_on_error(conn, exc)


class BasicAuthBackend(AuthenticationBackend):
    async def authenticate(self, conn: HTTPConnection) -> tuple[AuthCredentials, SimpleUser]:
        if "Authorization" not in conn.headers:
            raise AuthenticationError('Invalid basic auth credentials')
        auth = conn.headers["Authorization"]
        try:
            scheme, credentials = auth.split()
            if scheme.lower() != 'basic':
                raise AuthenticationError('Invalid basic auth credentials')

            decoded = base64.b64decode(credentials).decode("ascii")
        except (ValueError, UnicodeDecodeError, binascii.Error) as exc:
            raise AuthenticationError('Invalid basic auth credentials')

        email, _, password = decoded.partition(":")
        async with async_session_factory() as async_session:
            user = await authenticate(async_session, email, password)
            if not user or user.role != Roles.ADMIN:
                raise AuthenticationError('Invalid username or password')
        return AuthCredentials(["authenticated"]), SimpleUser(email)


def create_admin_panel(app: FastAPI, async_engine: AsyncEngine, title: str = 'Admin Panel'):
    admin = Admin(
        app,
        async_engine,
        title=title,
        middlewares=[Middleware(BasicAuthMiddleware, backend=BasicAuthBackend())]
    )

    for i in User_, Favorite_, Visit_, Category_, SubCategory_, Place_, Business_, Banner_:
        admin.add_model_view(i)
