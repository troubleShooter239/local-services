from fastapi import APIRouter, BackgroundTasks

from src.api.deps import db_d, get_user_or_none_d
from src.core.auth import get_user_by_email
from src.core.config import settings
from src.core.exceptions import EntityNotFound, InvalidVerificationCode
from src.core.mail import send_email
from src.core.redis import redis_client
from src.core.security import generate_confirmation_code, get_password_hash
from src.core.utils.constants import EMAIL_RESET_SUB
from src.schemas.validators import Email, Password

router = APIRouter(prefix='/password', tags=['password'])


@router.post('/{email}/reset')
async def reset(user: get_user_or_none_d, background_tasks: BackgroundTasks, email: Email):
    """
    Initiate password reset by sending a confirmation code to the user's email.

    Args:
        user: Current user object or None (dependency-injected).
        background_tasks (BackgroundTasks): FastAPI background task manager for sending email.
        email (Email): Email address of the account requesting password reset.

    Raises:
        EntityNotFound: If user with given email does not exist.

    Returns:
        None
    """
    if not user:
        raise EntityNotFound

    code = generate_confirmation_code()
    await redis_client.set(f"reset:{email}", code, settings.redis.ttl)
    send_email(background_tasks, EMAIL_RESET_SUB, email, f'{code}')


@router.post('/{email}/confirm')
async def confirm(db: db_d, email: Email, password: Password, code: int):
    """
    Confirm password reset and update user credentials.

    Args:
        db: Database session dependency.
        email (Email): Email address for which password is being reset.
        password (Password): New password for the account.
        code (int): Confirmation code sent via email.

    Raises:
        InvalidVerificationCode: If the provided code is missing or incorrect.
        EntityNotFound: If the user with the given email is not found.

    Returns:
        None
    """
    saved_code = await redis_client.get(f"reset:{email}")
    if not saved_code or saved_code != code:
        raise InvalidVerificationCode

    user = await get_user_by_email(db, email)
    if not user:
        raise EntityNotFound

    user.password = get_password_hash(password.get_secret_value())
    await db.commit()
    await redis_client.delete(f"reset:{email}")
