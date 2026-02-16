from fastapi import FastAPI, Depends, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.database.database import get_db_session
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.schemas.base_schemas import (
    BaseResponse,
    ValidationErrorResponse,
    NotFoundResponse,
    InternalServerErrorResponse,
    UnauthorizedResponse,
    ForbiddenResponse,
)
from app.api.v1.router import routers as v1_routers
from app.core.config import Configs

configs = Configs()

app = FastAPI(
    title="Scraping Task API Service",
    description="API service for managing scraping tasks",
    version="1.0.0",
    responses={
        200: {"model": BaseResponse, "description": "Successful Response"},
        401: {"model": UnauthorizedResponse, "description": "Unauthorized"},
        403: {"model": ForbiddenResponse, "description": "Forbidden"},
        404: {"model": NotFoundResponse, "description": "Not Found"},
        422: {"model": ValidationErrorResponse, "description": "Validation Error"},
        500: {
            "model": InternalServerErrorResponse,
            "description": "Internal Server Error",
        },
    },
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
    return JSONResponse(
        status_code=422,
        content=ValidationErrorResponse(
            message="Validation error", data={"errors": exc.errors()}
        ).model_dump(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content=InternalServerErrorResponse(
            message="An unexpected error occurred", data=None
        ).model_dump(),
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
