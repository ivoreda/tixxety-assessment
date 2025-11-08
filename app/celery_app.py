from celery import Celery
from .core.config import settings


celery_app = Celery(
"events",
broker=settings.redis_url,
backend=settings.redis_url,
include=["app.tasks.tickets"],
)


celery_app.conf.task_routes = {
"tasks.expire_ticket": {"queue": "tickets"},
}