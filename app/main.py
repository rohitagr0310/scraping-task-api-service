from fastapi import FastAPI, Depends, HTTPException
from fastapi.exceptions import RequestValidationError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

from app.database.database import get_db_session
from app.schemas.base_schemas import BaseResponse
from app.api.v1.router import routers as v1_routers
from app.api.ui.router import router as ui_router
from app.core.config import Configs
from app.middlewares.auth import AuthMiddleware
from app.core.exceptions import GlobalExceptionHandler

configs = Configs()

app = FastAPI(
    title="Scraping Task API Service",
    description="API service for managing scraping tasks",
    version="1.0.0",
)

# Add authentication middleware to enforce auth on all routes except those explicitly marked as public
app.add_middleware(middleware_class=AuthMiddleware)

# Register global exception handlers
app.add_exception_handler(
    exc_class_or_status_code=Exception,
    handler=GlobalExceptionHandler.general_exception_handler,
)
app.add_exception_handler(
    exc_class_or_status_code=RequestValidationError,
    handler=GlobalExceptionHandler.validation_exception_handler,
)
app.add_exception_handler(
    exc_class_or_status_code=HTTPException,
    handler=GlobalExceptionHandler.http_exception_handler,
)

# Include API routers
app.include_router(router=v1_routers, prefix=configs.API_V1_STR)

# Include UI (Jinja2) router
app.include_router(router=ui_router, prefix="/ui")


@app.get(
    path="/health",
    description="Check the health status of the API service",
    response_model=BaseResponse,
    tags=["general"],
)
async def health() -> BaseResponse:
    return {
        "message": "API service is healthy and running!",
        "data": {
            "status": "healthy",
        },
    }


@app.get(
    path="/health/database",
    description="Check the health status of the database connection",
    response_model=BaseResponse,
    tags=["general"],
)
async def database_health(
    db: AsyncSession = Depends(dependency=get_db_session),
) -> BaseResponse:
    await db.execute(
        statement=(text("SELECT 1"))
    )  # Simple query to check database connectivity

    return {
        "message": "database connection successful",
        "data": {"status": "healthy"},
    }
