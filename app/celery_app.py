"""
Celery configuration for the scraping task API service.
"""

from celery import Celery
from celery.schedules import crontab
from app.core.config import Configs

configs = Configs()

# Create Celery app
celery_app = Celery(
    "scraping_task_api",
    broker=configs.CELERY_BROKER_URL,
    backend=configs.CELERY_RESULT_BACKEND,
    include=["app.tasks.generate_product_embeddings"],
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
    beat_schedule={
        "generate-product-embeddings": {
            "task": "app.tasks.generate_product_embeddings",
            "schedule": crontab(hour=0, minute=0),  # Every day at midnight UTC
        },
    },
)
