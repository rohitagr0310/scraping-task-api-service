from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.schemas.base_schemas import (
    BaseResponse,
    ValidationErrorResponse,
)

from app.utils.error_formatter import format_validation_errors
from fastapi import HTTPException


class GlobalExceptionHandler:
    @staticmethod
    async def http_exception_handler(request, exc: HTTPException) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=BaseResponse(message=exc.detail, data=None).model_dump(),
        )

    @staticmethod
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

    @staticmethod
    async def general_exception_handler(request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content=BaseResponse(
                message="An unexpected error occurred", data=None
            ).model_dump(),
        )
