from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "moroova",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)


@celery_app.task(name="moroova.health.ping")
def ping_task() -> str:
    return "pong"
