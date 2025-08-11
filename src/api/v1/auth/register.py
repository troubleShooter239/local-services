from json import dumps, loads

from fastapi import APIRouter, BackgroundTasks, HTTPException, Response, status
from loguru import logger
from pydantic import EmailStr

from src.api.deps import db_d, authenticate_d
from src.core.config import settings
from src.core.exceptions import InvalidVerificationCode
from src.core.mail import send_email
from src.core.redis import redis_client
from src.core.security import generate_confirmation_code, get_password_hash, issue_tokens
from src.core.utils.constants import EMAIL_REGISTER_SUB
from src.models.users import User
from src.schemas.auth import RegisterRequest, Token

router = APIRouter(prefix='/register', tags=['register'])


@router.post("/", status_code=status.HTTP_202_ACCEPTED)
async def register(user: authenticate_d, background_tasks: BackgroundTasks, r: RegisterRequest):
    """
    Start registration process by sending a verification code to user's email.

    Args:
        user: Authenticated registration request (dependency-injected).
        background_tasks (BackgroundTasks): Background task manager for sending email.
        r (RegisterRequest): User registration details (role, surname, name, patronymic).

    Returns:
        None
    """
    code = generate_confirmation_code()
    await redis_client.set(f"verify:{user.email}", dumps({
        'password_hash': get_password_hash(user.password),
        'role': r.role,
        'surname': r.surname,
        'name': r.name,
        'patronymic': r.patronymic,
        'code': code
    }), ex=settings.redis.ttl)

    logger.debug(f'Sending verification email to: {user.email}')
    send_email(
        background_tasks,
        EMAIL_REGISTER_SUB,
        user.email,
        f"Your verification code is:\n{code}"
    )


@router.post('/verify/{email}', response_model=Token)
async def verify_email(response: Response, db: db_d, email: EmailStr, code: int) -> dict[str, str]:
    """
    Complete user registration by verifying email and creating the account.

    Args:
        response (Response): FastAPI response object (for setting cookies if needed).
        db: Database session dependency.
        email (EmailStr): Email to be verified.
        code (int): Verification code received via email.

    Raises:
        HTTPException: If verification code is expired or invalid.
        InvalidVerificationCode: If provided code does not match stored code.

    Returns:
        dict[str, str]: Newly issued access and refresh tokens.
    """
    raw = await redis_client.get(f"verify:{email}")
    if not raw:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, 'Verification expired or invalid.')

    t = loads(raw)
    if t["code"] != code:
        raise InvalidVerificationCode

    await redis_client.delete(f"verify:{email}")

    new_user = User(
        email=email, password=t["password_hash"], role=t['role'],
        surname=t['surname'], name=t['name'], patronymic=t['patronymic']
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    logger.info(f"Verification passed for {email}")

    return issue_tokens(response, new_user, settings.security)
