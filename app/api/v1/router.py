from fastapi import APIRouter

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.activity_logs import router as activity_logs_router
from app.api.v1.endpoints.change_preference_logs import (
    router as change_preference_logs_router,
)
from app.api.v1.endpoints.products import (
    router as products_router,
    admin_router as products_admin_router,
)
from app.api.v1.endpoints.scraper_runs import router as scraper_runs_router
from app.api.v1.endpoints.embedding_models import router as embedding_models_router
from app.api.v1.endpoints.embedding_runs import router as embedding_runs_router
from app.api.v1.endpoints.chat_ws import router as chat_ws_router


routers = APIRouter()

# Include auth router
routers.include_router(auth_router, prefix="/auth", tags=["auth"])

# Include users router
routers.include_router(
    users_router, prefix="/admin/users", tags=["admin-users-management"]
)

# Include activity logs router
routers.include_router(
    activity_logs_router, prefix="/admin/activity-logs", tags=["activity-logs"]
)

# Include change preference logs router
routers.include_router(
    change_preference_logs_router,
    prefix="/admin/change-preference-logs",
    tags=["change-preference-logs"],
)

# Include scraper runs router
routers.include_router(
    scraper_runs_router, prefix="/admin/scraper-runs", tags=["scraper-runs"]
)

# Include embeddings router
routers.include_router(
    embedding_models_router, prefix="/admin/embedding-models", tags=["embedding-models"]
)

# Include embedding runs router
routers.include_router(
    embedding_runs_router, prefix="/admin/embedding-runs", tags=["embedding-runs"]
)

# WebSocket chat endpoints (no prefix)
routers.include_router(chat_ws_router, prefix="", tags=["chat"])

# Include products routers
routers.include_router(products_router, prefix="/products", tags=["products"])
routers.include_router(
    products_admin_router, prefix="/admin/products", tags=["admin-products"]
)
