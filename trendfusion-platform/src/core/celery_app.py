# Celery App Configuration
from celery import Celery
from src.core.config import settings
from src.worker.beat_schedule import beat_schedule
celery_app = Celery(
    "trendfusion_worker",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL
)

# Configuration Tuning for Production
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Optimization: Prefetch multiplier 1 ensures long tasks (images) 
    # don't pile up on one worker while others are idle.
    worker_prefetch_multiplier=1,
    # Optimization: Acknowledge task only after completion (durability)
    task_acks_late=True,
)
celery_app.conf.beat_schedule = beat_schedule
# Auto-discover tasks in the 'src.worker' module
celery_app.autodiscover_tasks(["src.worker"])