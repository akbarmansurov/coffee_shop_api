from celery import Celery
from celery.schedules import crontab

from src.core.config import settings

celery_app = Celery(__name__, broker=settings.RABBITMQ_URL, backend=settings.REDIS_URL)


celery_app.conf.update(include=["src.user.tasks"])
celery_app.conf.update(
    task_acks_late=True,
    task_acks_on_failure_or_timeout=False,
    task_reject_on_worker_lost=True,
)


celery_app.conf.beat_schedule = {
    "cleanup-unverified-users-every-day": {
        "task": "cleanup_unverified_users_task",
        "schedule": crontab(hour=0, minute=0),
    }
}
