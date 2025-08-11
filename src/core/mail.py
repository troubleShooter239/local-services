"""Email sending utilities using FastAPI background tasks."""
from fastapi import BackgroundTasks
from fastapi_mail import FastMail, MessageSchema, MessageType, ConnectionConfig

from .config import settings


def send_email(background_tasks: BackgroundTasks, subject: str, email_to: str, body: str):
    """
    Send an email asynchronously using FastMail.

    Args:
        background_tasks (BackgroundTasks): FastAPI background tasks handler.
        subject (str): Email subject line.
        email_to (str): Recipient email address.
        body (str): HTML email body content.
    """
    message = MessageSchema(
        subject=subject, recipients=[email_to], body=body, subtype=MessageType.html,
    )
    fm = FastMail(ConnectionConfig(
        MAIL_USERNAME=settings.email.username,
        MAIL_PASSWORD=settings.email.password,
        MAIL_FROM=settings.email.from_,
        MAIL_PORT=settings.email.port,
        MAIL_SERVER=settings.email.server,
        MAIL_FROM_NAME=settings.email.from_name,
        MAIL_STARTTLS=settings.email.tls,
        MAIL_SSL_TLS=settings.email.ssl
    ))
    background_tasks.add_task(fm.send_message, message)
