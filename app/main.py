from fastapi import FastAPI, Depends, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.database.database import get_db_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.schemas.base_schemas import (
    BaseResponse,
    ValidationErrorResponse,
)
from app.api.v1.router import routers as v1_routers
from app.core.config import Configs
from app.utils.error_formatter import format_validation_errors

configs = Configs()

app = FastAPI(
    title="Scraping Task API Service",
    description="API service for managing scraping tasks",
    version="1.0.0",
)


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc: HTTPException) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content=BaseResponse(message=exc.detail, data=None).model_dump(),
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request, exc: RequestValidationError
) -> JSONResponse:
    formatted_errors = format_validation_errors(exc.errors())
    return JSONResponse(
        status_code=422,
        content=ValidationErrorResponse(
            message="Validation error", data={"errors": formatted_errors}
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=BaseResponse(
            message="An unexpected error occurred", data=None
        ).model_dump(),
    )


app.include_router(router=v1_routers, prefix=configs.API_V1_STR)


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
