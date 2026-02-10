from fastapi import FastAPI, Depends
from app.database.database import get_db_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.schemas.base_schemas import BaseResponse
from app.api.v1.router import routers as v1_routers
from app.core.config import Configs

configs = Configs()

app = FastAPI(
    title="Scraping Task API Service",
    description="API service for managing scraping tasks",
    version="1.0.0",
)


app.include_router(router=v1_routers, prefix=configs.API_V1_STR)


@app.get(
    path="/",
    description="Welcome endpoint for the Scraping Task API Service",
    response_model=BaseResponse,
    tags=["general"],
)
async def home() -> BaseResponse:
    return {
        "message": "Welcome to the Scraping Task API Service!",
        "data": {
            "version": "1.0.0",
            "description": "API service for managing scraping tasks",
        },
    }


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
