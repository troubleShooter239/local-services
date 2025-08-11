from fastapi import APIRouter

from . import banners, business, files, places, users
from .auth import login, logout, password, register

v1_router = APIRouter(prefix='/v1')
v1_router.include_router(banners.router)
v1_router.include_router(business.router)
v1_router.include_router(files.router)
v1_router.include_router(login.router)
v1_router.include_router(logout.router)
v1_router.include_router(password.router)
v1_router.include_router(places.router)
v1_router.include_router(register.router)
v1_router.include_router(users.router)


@v1_router.get("/ping")
async def ping() -> dict[str, str]:
    """
    Health-check endpoint.

    Returns:
        dict[str, str]: Simple JSON with "pong" message.
    """
    return {"message": "pong"}
