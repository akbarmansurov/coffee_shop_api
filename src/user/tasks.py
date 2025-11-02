from datetime import datetime, timedelta, timezone

from celery import shared_task
from sqlalchemy import delete, select

from celery_tasks.main import celery_app
from loggers import get_logger
from src.core.database import sync_session
from src.user.email import send_verification_mail_sync
from src.user.models import UserModel

logger = get_logger(__name__)


@shared_task(name="send_verification_mail_task")
def send_verification_mail_task(email: str, code: int) -> None:
    body = {"title": "Verification Message", "code": code}

    try:
        send_verification_mail_sync("Hello", email, body)
    except Exception as e:
        logger.error(f"Error during sending email message: {e}")


@shared_task(name="cleanup_unverified_users_task")
def cleanup_unverified_users_task():
    threshold = datetime.now(timezone.utc) - timedelta(days=2)

    with sync_session() as session:
        stmt = (
            delete(UserModel)
            .where(UserModel.is_verified == False)
            .where(UserModel.created_at < threshold)
        )
        result = session.execute(stmt)
        session.commit()
        deleted = result.rowcount or 0  # type: ignore

    logger.info(f"Deleted {deleted} unverified users older than 2 days")
