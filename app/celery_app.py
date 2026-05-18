"""
Celery configuration for the scraping task API service.
"""

from celery import Celery

from app.core.config import CeleryConfigs

configs = CeleryConfigs()

# Create Celery app
celery_app = Celery(
    configs.CELERY_APP_NAME,
    broker=configs.CELERY_BROKER_URL,
    backend=configs.CELERY_RESULT_BACKEND,
    include=configs.CELERY_IMPORTS,
)

# Celery configuration
celery_app.conf.update(
    # Task settings
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    # Worker settings
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    worker_disable_rate_limits=False,
    # Beat settings
    beat_schedule=configs.CELERY_BEAT_SCHEDULE,
)
