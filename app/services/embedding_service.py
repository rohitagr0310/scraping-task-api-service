from typing import Dict

from app.celery_app import celery_app


def trigger_embeddings_task() -> Dict[str, str]:
    """Send the generate_product_embeddings task to Celery and return task metadata."""
    async_result = celery_app.send_task("app.tasks.generate_product_embeddings")
    # async_result is an AsyncResult-like object with an id attribute
    task_id = getattr(async_result, "id", None)
    return {"task_id": task_id}
