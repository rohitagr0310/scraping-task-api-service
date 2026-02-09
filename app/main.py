from fastapi import FastAPI, Depends
from app.core.database import get_db_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.schemas.base_schemas import BaseResponse

app = FastAPI(
    title="Scraping Task API Service",
    description="API service for managing scraping tasks",
    version="1.0.0",
)


@app.get(
    path="/",
    description="Welcome endpoint for the Scraping Task API Service",
    response_model=BaseResponse,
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
)
async def health() -> BaseResponse:
    return {
        "message": "API service is healthy and running!",
        "data": {
            "status": "healthy",
        },
    }


@app.get(
    path="/database-health",
    description="Check the health status of the database connection",
    response_model=BaseResponse,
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
