from fastapi import APIRouter, BackgroundTasks, status

from src.api.deps import current_user_d
from src.core.mail import send_email
from src.schemas.auth import AccessPayload
from src.schemas.users import SendEmailNotificationRequest

router = APIRouter(prefix='/users', tags=['users'])


@router.post('/email-notification', status_code=status.HTTP_204_NO_CONTENT)
def send_email_notification(background_tasks: BackgroundTasks, r: SendEmailNotificationRequest):
    """
    Send an email notification to a specified recipient.

    Args:
        background_tasks (BackgroundTasks): FastAPI background task manager.
        r (SendEmailNotificationRequest): Email request data (subject, recipient, body).
    """
    send_email(background_tasks, r.sub, r.email, r.body)


@router.get("/current")
async def current(user: current_user_d) -> AccessPayload:
    """
    Get the currently authenticated user's access payload.

    Args:
        user (AccessPayload): Current user injected by dependency.

    Returns:
        AccessPayload: Current user's authentication payload.
    """
    return user
